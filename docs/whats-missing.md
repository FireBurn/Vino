# What's missing

Two parts of the driver aren't published. Here's what they're for and what you lose without them.
I've deliberately not described how to write them

## The block transform

- It's the step in the video encoder between reading a block of pixels and compressing the numbers that describe it
- Without it the driver can't encode a picture, so it can't show your desktop
- In the code, `transform()` in `video/haar/transform.rs` now logs an error and returns "not supported"

## Choosing which parts of the screen to send

- It's the step that works out, after something on screen changes, which pieces need to be encoded and sent again
- Without it every update is treated as a whole frame, which would be much more work even if the rest were there
- It was mostly in `video.rs` and `drm_sink/scanout.rs`

## What's still there

The rest of the driver is published, including dock detection, mode setting, the cursor, colour
management and the code that frames data for the dock

## Why

I'm holding these back only because of Synaptics' legal threats and because I can't fight them on
an even footing. Leaving them out isn't an admission that they, or anything else in Vino, infringe
any patent. The patents Synaptics rely on are public:
[GB2484736](https://lwn.net/images/pdf/GB2484736.pdf) and
[GB2485613](https://lwn.net/images/pdf/GB2485613.pdf)
