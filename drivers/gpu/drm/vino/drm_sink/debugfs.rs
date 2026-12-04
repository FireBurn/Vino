// SPDX-License-Identifier: GPL-2.0

//! debugfs: the device state, the session keys, and a forced keyframe.
//!
//! The pixels on the video endpoints are plaintext, but the control plane that programs the dock
//! is sealed, so a usbmon capture of a misbehaving dock cannot be read without the keys this
//! session used. `keys` lists every key the device has held since it bound, so a capture can be
//! decrypted after the fact, including one taken across a failed bring-up attempt. `state` is the
//! driver's view of each connector, with the timing the dock was programmed with alongside the
//! depth the encoder is using; a mismatch between the two is what a garbled panel looks like from
//! the inside. Writing to `keyframe` resends every lit connector's last frame in full, which
//! separates a stream that is still wrong from a dock that is holding stale content. Writing a
//! connector index to `reengage` re-runs that connector's downstream sink enable, which recovers a
//! monitor the dock stopped reporting without re-enumerating the dock.

use super::*;
use core::fmt;
use kernel::{debugfs, str::CString, uaccess::UserSliceReader};

/// How many keys the history keeps. A bring-up retries at most eight times, and each attempt
/// installs one control key and then one video key per connector.
const KEY_HISTORY: usize = 16;

#[derive(Clone, Copy)]
enum KeyKind {
    Control,
    Video(u8),
}

#[derive(Clone, Copy)]
struct KeyRecord {
    at: Instant<Monotonic>,
    kind: KeyKind,
    key: [u8; 16],
    nonce: [u8; 8],
}

/// The most recent keys the device has used, oldest overwritten first.
pub(super) struct KeyHistory {
    records: [Option<KeyRecord>; KEY_HISTORY],
    next: usize,
}

impl KeyHistory {
    pub(super) const fn new() -> Self {
        Self {
            records: [None; KEY_HISTORY],
            next: 0,
        }
    }

    fn push(&mut self, record: KeyRecord) {
        self.records[self.next] = Some(record);
        self.next = (self.next + 1) % KEY_HISTORY;
    }

    /// The records oldest first.
    fn iter(&self) -> impl Iterator<Item = &KeyRecord> + '_ {
        let (newer, older) = self.records.split_at(self.next);
        Iterator::chain(older.iter(), newer.iter()).flatten()
    }
}

struct Hex<'a>(&'a [u8]);

impl fmt::Display for Hex<'_> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        for b in self.0 {
            write!(f, "{b:02x}")?;
        }
        Ok(())
    }
}

impl VinoDrmData {
    /// Record the control-plane key an authentication produced. `riv` is the outgoing AES-CTR
    /// nonce, as [`crate::cp::seal_interactive`] uses it.
    pub(crate) fn note_control_key(&self, key: &crate::cp::SessionKey, riv: &[u8; 8]) {
        self.key_history.lock().push(KeyRecord {
            at: Instant::<Monotonic>::now(),
            kind: KeyKind::Control,
            key: *key.raw(),
            nonce: *riv,
        });
    }

    /// Record the video keys a control setup delivered, laid out as [`crate::cp::VideoKey`]
    /// reads them.
    pub(super) fn note_video_keys(&self, keys: &[kernel::crypto::Secret<32>]) {
        let at = Instant::<Monotonic>::now();
        let mut history = self.key_history.lock();
        for (connector, blob) in keys.iter().enumerate().take(self.connector_count()) {
            let mut key = [0u8; 16];
            let mut nonce = [0u8; 8];
            key.copy_from_slice(&blob[..16]);
            nonce.copy_from_slice(&blob[16..24]);
            history.push(KeyRecord {
                at,
                kind: KeyKind::Video(connector as u8),
                key,
                nonce,
            });
        }
    }

    /// Resend the last frame of every lit connector as a keyframe, re-encoded from scratch.
    ///
    /// The frame goes through the settle repaint, so this works on an idle desktop where the
    /// compositor has nothing new to commit.
    fn force_keyframe(&self, dev: &VinoDrmDevice) {
        if self.shutting_down.load(Ordering::Acquire) {
            return;
        }
        for connector in 0..self.connector_count() {
            if self.modeset_requested[connector].load(Ordering::Acquire) == 0 {
                continue;
            }
            let Some(mut frame) = self.last_presented.lock()[connector].clone() else {
                continue;
            };
            frame.clips[0] = (0, 0, frame.w, frame.h);
            frame.nclips = 1;
            self.strip_hashes.lock()[connector] = None;
            self.dirty_ttl.lock()[connector] = None;
            self.owe_keyframe(connector);
            self.settle_repaint.lock()[connector] =
                Some((Instant::<Monotonic>::now(), frame, true));
            self.enqueue_scanout(dev, connector);
        }
    }
}

fn write_timing(f: &mut fmt::Formatter<'_>, timing: Option<crate::cp::Timing>) -> fmt::Result {
    let Some(t) = timing else {
        return write!(f, "none");
    };
    write!(
        f,
        "{}x{}@{} clk={}0kHz h={}/{}/{} v={}/{}/{} sync={:#06x} stride={} rows={} vic={:#06x} \
         ten_bit={} st2084={} dual={}",
        t.hactive,
        t.vactive,
        t.refresh_hz,
        t.pixel_clock_10khz,
        t.hblank,
        t.hsync_front,
        t.hsync_width,
        t.vblank,
        t.vsync_front,
        t.vsync_width,
        t.sync_flags,
        t.stride,
        t.total_rows,
        t.vic_word,
        u8::from(t.ten_bit),
        u8::from(t.st2084),
        u8::from(t.dual_nivo),
    )
}

fn age_ms(at: Option<Instant<Monotonic>>) -> i64 {
    at.map_or(-1, |t| t.elapsed().as_millis())
}

fn write_state(debug: &DebugData, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    let data: &VinoDrmData = &debug.dev;
    let profile = debug.profile;
    let bit = |word: u32, n: usize| u8::from(word & (1u32 << n) != 0);

    writeln!(
        f,
        "dock \"{}\" strip_blocks_x={} selector_shift={} band_parity={} steady_sub={:#x} \
         video_on_ctrl_pipe={}",
        profile.name,
        profile.protocol.strip_blocks_x,
        profile.protocol.connector_selector_shift,
        u8::from(profile.protocol.band_parity_bit),
        profile.protocol.steady_record_sub_bit,
        u8::from(data.video_on_ctrl_pipe()),
    )?;
    writeln!(
        f,
        "session live={} engaged={} activation_ready={} silent_ms={} shutting_down={}",
        u8::from(data.cp_link_alive()),
        u8::from(data.cp_engaged()),
        u8::from(data.kms_activation_ready()),
        data.cp_silent_for_ms(),
        u8::from(data.shutting_down.load(Ordering::Acquire)),
    )?;
    // The link mutex is held across every control transaction, so a wedged one would hang this
    // read; report it as busy instead.
    match data.cp_link.try_lock() {
        Some(guard) => match guard.as_ref() {
            Some(link) => writeln!(
                f,
                "link wire_seq={} counter={}",
                link.wire_seq, link.counter
            )?,
            None => writeln!(f, "link none")?,
        },
        None => writeln!(f, "link busy")?,
    }
    let present = data.connectors_present.load(Ordering::Acquire);
    let ten_bit = data.connector_ten_bit.load(Ordering::Acquire);
    let max_bpc = data.connector_max_bpc.load(Ordering::Acquire);
    let blanked = data.self_blanked.load(Ordering::Acquire);
    let bracket = data.blank_bracket_open.load(Ordering::Acquire);
    let keyframe = data.keyframe_pending.load(Ordering::Acquire);
    let opened = data.stream_opened.load(Ordering::Acquire);
    let repair = data.repair_connectors.load(Ordering::Acquire);
    writeln!(
        f,
        "dock connectors={} cmd_busy={} kms_retries={} frame_period_us={} budget_bps={}",
        data.connector_count(),
        u8::from(data.cmd_busy.load(Ordering::Acquire)),
        data.kms_retries.load(Ordering::Acquire),
        data.frame_period_us(),
        data.stream_budget_bps.load(Ordering::Acquire),
    )?;

    let programmed = *data.programmed_timing.lock();
    let requested = *data.last_timing.lock();
    let last_frame = *data.last_frame.lock();
    let last_video = *data.last_video_at.lock();
    for n in 0..data.connector_count() {
        let edid_len = data.cached_edids.lock()[n].as_ref().map_or(0, |e| e.len());
        writeln!(f)?;
        writeln!(
            f,
            "connector {n} present={} edid={edid_len} mode_requested={:#x} mode_active={:#x}",
            bit(present, n),
            data.modeset_requested[n].load(Ordering::Acquire),
            data.modeset_active[n].load(Ordering::Acquire),
        )?;
        write!(f, "  programmed ")?;
        write_timing(f, programmed[n])?;
        writeln!(f)?;
        // `requested` is what the encoder sizes its frames by; `programmed` is what the dock last
        // accepted. Apart from the shared-endpoint flag, which is filled in at send time, they
        // differ only while a mode set is in flight.
        write!(f, "  requested  ")?;
        write_timing(f, requested[n])?;
        if let (Some(mut p), Some(r)) = (programmed[n], requested[n]) {
            p.dual_nivo = r.dual_nivo;
            if p != r {
                write!(f, " MISMATCH")?;
            }
        }
        writeln!(f)?;
        // The encoder follows the depth the dock was programmed with. The wire decision is what
        // the next mode set would carry; when the two differ the dock has not been reprogrammed
        // since the decision changed, which is how a wake garbles a panel.
        let encoder_ten_bit = matches!(
            data.geometry_for_connector(n as u8).depth(),
            crate::video::haar::Depth::Ten
        );
        let wire_ten_bit = data.connector_wire_ten_bit(n as u8);
        let programmed_ten_bit = programmed[n].map(|t| t.ten_bit);
        writeln!(
            f,
            "  depth buffer_ten_bit={} wire_ten_bit={} encoder_ten_bit={} programmed_ten_bit={} \
             max_bpc={}{}",
            bit(ten_bit, n),
            u8::from(wire_ten_bit),
            u8::from(encoder_ten_bit),
            programmed_ten_bit.map_or(-1, i32::from),
            (max_bpc >> (n * 4)) & 0xf,
            if programmed_ten_bit.is_some_and(|p| p != wire_ten_bit || p != encoder_ten_bit) {
                " MISMATCH"
            } else {
                ""
            },
        )?;
        writeln!(
            f,
            "  stream opened={} seal_seq={} keyframe_owed={} settle_budget={} repair={} \
             self_blanked={} bracket_open={} presence_reply={:#x}",
            bit(opened, n),
            data.video_seal_seq[n].load(Ordering::Acquire),
            bit(keyframe, n),
            data.settle_budget[n].load(Ordering::Acquire),
            bit(repair, n),
            bit(blanked, n),
            bit(bracket, n),
            data.presence_reply[n].load(Ordering::Acquire),
        )?;
        writeln!(
            f,
            "  scanout fails={} skip={} last_frame_ms={} last_video_ms={}",
            data.scanout_fails[n].load(Ordering::Acquire),
            data.scanout_skip[n].load(Ordering::Acquire),
            age_ms(last_frame[n]),
            age_ms(last_video[n]),
        )?;
    }
    Ok(())
}

fn write_keys(debug: &DebugData, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    let data: &VinoDrmData = &debug.dev;
    for record in data.key_history.lock().iter() {
        let age = record.at.elapsed().as_millis();
        match record.kind {
            KeyKind::Control => write!(f, "control age_ms={age}")?,
            KeyKind::Video(n) => write!(f, "video connector={n} age_ms={age}")?,
        }
        writeln!(f, " key={} riv={}", Hex(&record.key), Hex(&record.nonce))?;
    }
    Ok(())
}

fn trigger_keyframe(debug: &DebugData, _input: &mut UserSliceReader) -> Result {
    let data: &VinoDrmData = &debug.dev;
    data.force_keyframe(&debug.dev);
    Ok(())
}

fn trigger_reengage(debug: &DebugData, input: &mut UserSliceReader) -> Result {
    let data: &VinoDrmData = &debug.dev;
    let mut buf = [0u8; 16];
    let len = input.len().min(buf.len());
    input.read_slice(&mut buf[..len])?;
    let text = core::str::from_utf8(&buf[..len]).map_err(|_| EINVAL)?;
    let connector: usize = text.trim().parse().map_err(|_| EINVAL)?;
    if connector >= data.connector_count() {
        return Err(EINVAL);
    }
    data.request_reengage(connector);
    Ok(())
}

/// What the debugfs files read: the device, and the profile it was matched to.
pub(crate) struct DebugData {
    dev: ARef<VinoDrmDevice>,
    profile: &'static crate::profile::DockProfile,
}

/// The device's debugfs directory, removed when it is dropped.
pub(crate) type DebugDir = debugfs::Scope<DebugData>;

/// Create `vino-<name>` at the debugfs root for `dev`, `name` being the USB interface's.
///
/// The directory holds a reference to the device, so it must be owned by something that is
/// dropped at unbind rather than by the device itself.
pub(crate) fn create(
    name: &CStr,
    dev: ARef<VinoDrmDevice>,
    profile: &'static crate::profile::DockProfile,
) -> Result<Pin<KBox<DebugDir>>> {
    let name = CString::try_from_fmt(fmt!("vino-{name}"))?;
    KBox::pin_init(
        debugfs::Scope::dir(DebugData { dev, profile }, &name, |debug, dir| {
            dir.read_callback_file(c"state", debug, &write_state);
            dir.read_callback_file(c"keys", debug, &write_keys);
            dir.write_only_callback_file(c"keyframe", debug, &trigger_keyframe);
            dir.write_only_callback_file(c"reengage", debug, &trigger_reengage);
        }),
        GFP_KERNEL,
    )
}
