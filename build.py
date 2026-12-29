#!/usr/bin/env python3
"""Write the static pages of vino.fireburn.co.uk."""
import fbnav
import html
import pathlib
import re
import stmt
import sys

CONTACT = sys.argv[1] if len(sys.argv) > 1 else "mike@fireburn.co.uk"
OUT = pathlib.Path(__file__).parent

LWN = "https://lwn.net/Articles/1102549/"
CORR = "synaptics-correspondence-jul-oct-2026.pdf"
AUG = "https://lwn.net/images/pdf/Cease_and_Desist_Notice_Mike_Lothian_08-17-2026.pdf"
OCT = "https://lwn.net/images/pdf/Cease_and_Desist_Notice_Mike_Lothian_10-05-2026.pdf"
RFC1 = "https://lkml.iu.edu/2606.2/03354.html"
RFC2 = "https://lkml.iu.edu/2607.0/05359.html"
V3 = "https://lists.freedesktop.org/archives/dri-devel/2026-August/591537.html"
EXT = "https://lists.freedesktop.org/archives/dri-devel/2026-October/603036.html"
KEMP = "https://lkml.rescloud.iu.edu/hypermail/linux/kernel/2610.1/14966.html"
PHX = "https://www.phoronix.com/news/Synaptics-Blocks-Vino-Driver"

PAGES = [("index", "Home"), ("what-happened", "What happened"), ("how-it-works", "How it works"),
         ("fighting-back", "Fighting back"), ("filings", "The filings"), ("support", "Support"), ("news", "In the news"),
         ("contact", "Contact")]


def a(url, text):
    return f'<a href="{url}">{text}</a>'


def mail_html(name):
    raw = (OUT / "mail" / f"{name}.txt").read_text(encoding="utf-8").strip()
    paras = []
    for block in re.split(r"\n\s*\n", raw):
        t = html.escape(" ".join(block.split("\n")), quote=False)
        t = re.sub(r"(https?://[^\s<]+?)([.,)]*)(?=\s|$|<)", r'<a href="\1">\1</a>\2', t)
        paras.append(t)
    return "<br><br>".join(paras)


def entry(date, title, text, *sources, mails=()):
    links = ", ".join(a(u, t) for t, u in sources)
    src = f' <span class="src">Source: {links}</span>' if links else ""
    box = ""
    for name, h in mails:
        who = "me" if h.startswith("From: Mike Lothian") else "Synaptics"
        box += (f'<details><summary>Full email from {who}</summary><div class="mail">'
                f'<span class="hdr">{h}</span><br><br>{mail_html(name)}</div></details>')
    return f"<li><strong>{date}: {title}</strong><br>{text}{src}{box}</li>"


def stage(heading, *entries):
    return f'<h2>{heading}</h2><ol class="timeline">' + "".join(entries) + "</ol>"


def hdr(frm, to, sent, cc=None, att=None):
    h = f"From: {frm}<br>To: {to}<br>"
    if cc:
        h += f"Cc: {cc}<br>"
    h += f"Sent: {sent}"
    if att:
        h += f"<br>Attachments: {att}"
    return h


OIN_CC = ("Michal Lukaszek, Samuel Y. Shen, Edward Meintzer, Keith Bergelt and Raffi Gostanian (Open Invention Network), "
          "Dave Airlie, Rebecca Rumbul (Rust Foundation), Greg Kroah-Hartman and the dri-devel mailing list")
ME = "Mike Lothian"
AB = "Andrew Bateman (Synaptics)"


def fact(text, source):
    return f'<li>{text} <span class="src">Source: <code>{source}</code></span></li>'


ESP = "https://worldwide.espacenet.com/patent/search?q=pn%3D"


def patent_docs(items):
    return "".join(f'<li>{ref}: {a(ESP + pn, label)}, "{title}"</li>' for ref, label, pn, title in items)


def papers(items):
    return "".join(f"<li>{ref}: {text}</li>" for ref, text in items)


DOCS_613 = [
    ("D1", "WO 2005/083558 A1", "WO2005083558A1", "Computer network architecture and method of providing display data"),
    ("D2", "EP 0525425 A2", "EP0525425A2", "Video RAM architecture incorporating hardware decompression"),
    ("D3", "US 6,020,924", "US6020924A", "Reduced memory size set top box which stores frames and associated motion vectors which indicate which block or blocks are to be retrieved from memory"),
    ("D4", "US 7,430,681 B1", "US7430681B1", "Methods and apparatus for interfacing a drawing memory with a remote display controller"),
    ("D5", "US 2005/0052465 A1", "US2005052465A1", "Wireless keyboard, video, mouse device"),
    ("E1", "WO 2007/075134 A2", "WO2007075134A2", "Method and system for cost-efficient, high-resolution graphics/image display system"),
    ("E3", "US 2003/0079919 A1", "US2003079919A1", "System and method for displaying an image on a network attachable display device"),
    ("E4", "WO 2009/053780 A2", "WO2009053780A2", "Frame buffer compression for video processing devices"),
    ("E5", "US 7,788,412 B2", "US7788412B2", "Display system and method"),
    ("E6", "US 2006/0282855 A1", "US2006282855A1", "Multiple remote display system"),
    ("E7", "WO 2007/023254 A2", "WO2007023254A2", "Image data processing"),
    ("E8", "US 7,747,086 B1", "US7747086B1", "Methods and apparatus for encoding a shared drawing memory"),
    ("E9", "EP 0525426 A1", "EP0525426A1", "Compressed image frame buffer for high resolution full color, raster displays"),
    ("E10", "US 6,424,342 B1", "US6424342B1", "Decompressing and compositing graphical image data"),
    ("E12", "US 4,847,677", "US4847677A", "Video telecommunication system and method for compressing and decompressing digital color video data"),
]
PAPERS_613 = [
    ("E2", "AMD Geode GX1 Processor Data Book, Revision 5.0, December 2003"),
    ("E11", "J. M. Gilbert, \"Text / Graphics and Image Transmission over Bandlimited Lossy Links\", PhD thesis, University of California, Berkeley, 19 May 2000 (Memorandum No. UCB/ERL M00/30)"),
]
DOCS_736 = [
    ("D1", "WO 2005/083558 A1", "WO2005083558A1", "Computer network architecture and method of providing display data"),
    ("D2", "WO 2009/053780 A2", "WO2009053780A2", "Frame buffer compression for video processing devices"),
    ("D4", "US 2002/0080873 A1", "US2002080873A1", "Method and apparatus for streaming video data"),
    ("D5", "US 5,485,212", "US5485212A", "Software video compression for teleconferencing"),
    ("E5", "US 7,788,412 B2", "US7788412B2", "Display system and method"),
    ("E6", "US 2009/0046937 A1", "US2009046937A1", "Method and system for data compression"),
    ("E7", "WO 2007/023254 A2", "WO2007023254A2", "Image data processing"),
    ("E8", "US 2004/0008212 A1", "US2004008212A1", "Reshaping irregularly-shaped images for improved compression"),
    ("E9", "US 5,990,852", "US5990852A", "Display screen duplication system and method"),
    ("E10", "US 5,434,567", "US5434567A", "Encoding image signals by further transforming transformed DC signals"),
    ("E11", "US 2007/0165959 A1", "US2007165959A1", "2-dimensional signal encoding/decoding method and device"),
]
PAPERS_736 = [
    ("D3", "N. Yamazaki and T. Tanaka, \"ZYWRLE: Enhanced VNC Codec for Motion Picture\", IEICE Transactions on Information and Systems (Japanese edition), Vol. J90-D, No. 7, pp. 1790 to 1798, July 2007"),
    ("E1", "T. Richardson, \"The RFB Protocol\", RealVNC Ltd, versions 3.3 (2002) and 3.8 (2006)"),
    ("E2", "T. Richardson, Q. Stafford-Fraser, K. R. Wood and A. Hopper, \"Virtual Network Computing\", IEEE Internet Computing, vol. 2, no. 1, pp. 33 to 38, January/February 1998"),
    ("E3", "J. Senecal, P. Lindstrom, M. Duchaineau and K. Joy, \"An improved N-bit to N-bit reversible Haar-like transform\", Proceedings of the 12th Pacific Conference on Computer Graphics and Applications (Pacific Graphics 2004), pp. 371 to 380, October 2004"),
    ("E4", "LibVNCServer source history: commits 059afcdf (29 January 2008) and 26b79b89 (4 February 2008), in the x11vnc 0.9.4 release tagged on 17 September 2008"),
]

STATEMENTS = {
    "GB2485613": dict(src="src/GB2485613-statement.html", pdf="GB2485613 statement.pdf", pages=37,
                      form="GB2485613 Form 17 (redacted).pdf", docs=DOCS_613),
    "GB2484736": dict(src="src/GB2484736-statement.html", pdf="GB2484736 statement.pdf", pages=24,
                      form="GB2484736 Form 17 (redacted).pdf", docs=DOCS_736),
}


def statement_href(pn):
    return f"statement-{pn.lower()}.html"


DOC = "Documentation/gpu/vino.rst"
OPINIONS = "https://www.gov.uk/guidance/requests-for-opinions-2026"

BODY = {
    "index": f"""
<div class="latest"><p><strong>Latest, 22 December:</strong> The UK Intellectual Property Office has listed both of my requests for its opinion on whether Synaptics' two patents are valid, as 26/26 and 27/26. {a("filings.html", "See what I filed and what happens next")}, or read the statements in full: {a(statement_href("GB2485613"), "GB2485613")} and {a(statement_href("GB2484736"), "GB2484736")}</p></div>
<p>Hi, I'm Mike. I had a dock with a DisplayLink chip in it that I wanted to work properly on Linux,
so in my own time I started writing a driver for it. That became Vino, a DRM driver written in Rust
for DisplayLink DL3 USB docks.</p>
<h2>Where things stand</h2>
<p>Synaptics, who own DisplayLink, say Vino infringes two of their UK patents, GB2484736 and
GB2485613. I don't agree, and I'm disputing it.</p>
<p>The deadline I gave Synaptics passed without a reply, so on 21 December I asked the UK Intellectual Property Office for its opinion on whether the two patents are valid. You can read what I filed on {a("filings.html", "the filings page")}.</p>
<p>The code is back up at <a href="https://github.com/FireBurn/Vino">github.com/FireBurn/Vino</a>,
with <a href="how-it-works.html#whats-missing">some parts held back</a>, and there's a full kernel tree on the
<a href="https://github.com/FireBurn/linux/tree/vino"><code>vino</code> branch</a>. Without those parts it
can't encode a picture for now.</p>
<p>I want to be clear about why. The code I'm holding back is code Synaptics have taken issue with,
and I'm only holding it back because of their legal threats and because I can't fight them on an
even footing. It isn't because I think they're right. I don't, and I'm still disputing it.</p>
<p>Thanks for taking the time to read about it. You can see {a("what-happened.html", "what happened")},
{a("fighting-back.html", "what I'm doing about it")} and {a("support.html", "how you can help")}.</p>
<p>Cheers<br>Mike</p>
""" ,
    "what-happened": f"""
<h2>In short</h2>
<ul>
<li>I started writing Vino, a Linux driver for DisplayLink DL3 docks, as a hobby, and posted it for review in June</li>
<li>In July I asked Synaptics for help, and they replied that DisplayLink is protected by patents</li>
<li>In August Synaptics sent a cease and desist notice. In October they sent claim charts for two UK patents, GB2484736 and GB2485613, and said they would otherwise seek US$25,000, rising by at least US$25,000 a week, and an injunction</li>
<li>I don't accept that I infringe either patent, or that the patents are valid</li>
<li>The repository was taken down. In December I put it back with two parts held back</li>
<li>On 4 December I asked Synaptics for a written commitment not to pursue Vino. I said that if I hadn't heard by Friday 18 December I'd go ahead with the challenge</li>
<li>The deadline passed without a reply. On 21 December I filed two requests with the UK Intellectual Property Office for opinions on whether the two patents are valid</li>
<li>On 22 December the IPO listed both requests, as 26/26 and 27/26. It hasn't given its opinion on either yet</li>
</ul>
<p>The steps below are in date order, in five stages. Where there's an email, click <em>Full email</em> to read it where it sits. The emails are word for word, apart from Synaptics' signature blocks and footers, and I've left out email addresses. You can also read {a(CORR, "all of them in one PDF")}, which I put together on 14 October.</p>
""" + "".join([
        stage("1. Building Vino",
            entry("17 June 2026", "First patches posted", "I posted the first Vino patches to the Linux kernel mailing lists as a request for comments, and asked for help with the part I was stuck on.",
                  ("mailing list", RFC1)),
            entry("2 July 2026", "Version 2", "I posted version 2.", ("mailing list", RFC2))),
        stage("2. Asking Synaptics for help",
            entry("5 July 2026", "I wrote to Synaptics", "I emailed a Synaptics engineer to tell them what I was working on and to ask if they could give me any pointers.",
                  mails=[("m1", hdr(ME, "Łukasz Spintzyk (Synaptics)", "Sunday 5 July 2026, 13:49"))]),
            entry("20 July 2026", "Synaptics replied", "Someone else at Synaptics replied, saying that DisplayLink is proprietary and protected by patents, including in the UK.",
                  mails=[("s2", hdr("Michal Lukaszek (Synaptics)", ME, "Monday 20 July 2026, 09:23"))])),
        stage("3. The legal threats",
            entry("17 August 2026", "Cease and desist notice", "Synaptics sent a cease and desist notice with a list of patents, and asked for a signed undertaking by 28 August.",
                  ("notice", AUG), ("LWN", LWN),
                  mails=[("s3", hdr(AB, ME, "Monday 17 August 2026, 22:18", att="the cease and desist notice (linked above)"))]),
            entry("26 August 2026", "Version 3", "I posted version 3.", ("mailing list", V3)),
            entry("27 August 2026", "I asked for details", "I wrote back asking which patents and claims they meant, and how their Open Invention Network (OIN) membership fitted in.",
                  mails=[("m4", hdr(ME, AB, "Thursday 27 August 2026, 11:01"))]),
            entry("18 and 19 September 2026", "I followed up", "I hadn't heard anything, so I followed up. Synaptics replied that it would send claim charts and a demand for compensation within two weeks, and that DisplayLink technology is not licensed through OIN.",
                  mails=[("m5", hdr(ME, "Andrew Bateman and Michal Lukaszek (Synaptics)", "Friday 18 September 2026, 16:42")),
                         ("s6", hdr(AB, ME, "Saturday 19 September 2026, 02:22", cc="Michal Lukaszek and Samuel Y. Shen"))]),
            entry("5 October 2026", "Claim charts and a demand", "Synaptics sent claim charts for GB2484736 and GB2485613. It demanded that I stop, identify where the work had been published and to whom it had been supplied, and sign an undertaking by 11 October. It said it would otherwise seek US$25,000, increasing by at least US$25,000 a week, and an injunction.",
                  ("notice", OCT),
                  mails=[("s7", hdr(AB, ME, "Tuesday 6 October 2026, 04:23", cc="Michal Lukaszek and Samuel Y. Shen",
                                    att="the follow-up notice (linked above) and two claim charts"))]),
            entry("6 and 7 October 2026", "I asked for more time", "I was on holiday, so I asked for more time and offered to pause public work on the encoding code named in the charts while we talked. Synaptics extended the deadline to 18 October and said it would not grant a licence.",
                  ("mailing list", EXT),
                  mails=[("m8", hdr(ME, AB, "Tuesday 6 October 2026, 05:47", cc=OIN_CC)),
                         ("s9", hdr(AB, ME, "Wednesday 7 October 2026, 00:24", cc=OIN_CC))]),
            entry("14 October 2026", "Letter from Synaptics' UK lawyers", "J A Kemp LLP wrote to me on behalf of Synaptics. I replied the same day, saying that I do not accept that I have infringed either patent and that I do not accept the patents are valid.",
                  ("my reply, with attachments", KEMP)),
            entry("October 2026", "OIN's position", "LWN reported that OIN had concluded its protection did not extend to this work because codecs fall outside its Linux System Definition.",
                  ("LWN", LWN))),
        stage("4. Taking Vino down, and putting it back",
            entry("By 4 November 2026", "Vino taken down", "The Vino repository had been taken down.", ("Phoronix, 4 November", PHX), ("LWN", LWN)),
            entry("December 2026", "Vino back, with parts held back", "I put the code back up with some parts held back.", ("GitHub", "https://github.com/FireBurn/Vino"))),
        stage("5. The deadline, and the filings",
            entry("4 December 2026", "A last email to Synaptics", "I sent Synaptics, its UK patent attorneys and onsemi, which is buying Synaptics, a last email asking them to reconsider before I challenge the two patents. I asked for a written commitment not to pursue Vino, or the people who develop and use it, under them, for example a royalty-free licence or a covenant not to sue. I said that if I hadn't heard by Friday 18 December I'd go ahead with the challenge.",
                  ("dri-devel list", "https://lists.freedesktop.org/archives/dri-devel/2026-December/622981.html"),
                  mails=[("m9", hdr(ME, "Andrew Bateman and four other people at Synaptics",
                                    "Friday 4 December 2026, 18:38",
                                    cc="other Synaptics staff, J A Kemp LLP, onsemi, LWN, the Open Invention Network, the Rust Foundation, Dave Airlie, Greg Kroah-Hartman and the dri-devel mailing list"))]),
            entry("18 December 2026", "The deadline passed", "The deadline I gave Synaptics passed without a reply."),
            entry("21 December 2026", "I asked the IPO for opinions", f"I filed two requests with the UK Intellectual Property Office for opinions on whether GB2484736 and GB2485613 are valid. I did it myself, without a lawyer, and it cost £250 for each. Everything I filed is on {a('filings.html', 'the filings page')}."),
            entry("21 December 2026", "I told Synaptics", "I replied on the same email thread to say that I'd filed, and noted that the IPO register shows DisplayLink's address for service on both patents was changed to J A Kemp LLP on 17 December, notified on 11 December. One correction: the email says both requests are on novelty and inventive step, but the request on GB2484736 is on inventive step only. GB2485613 covers both, and the statements and the filings page have it right.",
                  mails=[("m10", hdr(ME, "Andrew Bateman and four other people at Synaptics",
                                    "Monday 21 December 2026, 13:43",
                                    cc="other Synaptics staff, J A Kemp LLP, onsemi, LWN, the Open Invention Network, the Rust Foundation, Dave Airlie, Greg Kroah-Hartman and the dri-devel mailing list"))]),
            entry("22 December 2026", "The IPO listed both requests", "The IPO acknowledged both requests and numbered them 26/26 (GB2485613) and 27/26 (GB2484736). They're open for observations until 19 January 2027.",
                  ("IPO list of 2026 requests", OPINIONS)))
        + f"""<p>What happens next is on {a("filings.html", "the filings page")}. You can also read more on {a("fighting-back.html", "what I'm doing about it")}, and see {a("support.html", "how you can help")}.</p>""",
]),
    "how-it-works": """
<p>This is how Vino gets a picture from your computer onto a monitor plugged into a DisplayLink DL3 dock, from the moment you plug it in. It also covers the two parts of the driver I've held back, which sit in the middle of that journey, and why.</p>
<p>The short lists name the file in the Vino source each point comes from. The rest is my own description, written from watching my driver talk to my dock and from the published HDCP specification. There's no code here, and I've left out keys, tables and fixed constants.</p>
<ul>
<li><a href="#finding">Finding the dock</a></li>
<li><a href="#talking">Talking to the dock</a></li>
<li><a href="#mode">Setting a mode</a></li>
<li><a href="#pictures">Sending pictures</a></li>
<li><a href="#whats-missing">What's held back, and why</a></li>
<li><a href="#faster">Making it work faster</a></li>
<li><a href="#kwin">Telling the driver what changed</a></li>
</ul>
<h2 id="finding">Finding the dock</h2><ul>""" + "".join([
        fact("The driver binds to any device from vendor <code>17e9</code> with a DL3 display interface (class <code>ff</code>, subclass 0, protocol 3), not to a list of product IDs.", DOC),
        fact("Three hardware families are supported: Ella (DL-3x00), Ridge (DL-6xxx) and Navarro (DL-7000).", DOC),
        fact("The family is read from a vendor descriptor in the dock's USB configuration, so it is known when the device is probed. A dock of an unsupported family is declined by name.", DOC),
        fact("The number of connectors comes from how many video endpoints the device exposes.", DOC),
    ]) + """</ul>
<h2 id="talking">Talking to the dock</h2>
<p>A DL3 dock is a small computer on the end of a USB cable, and it won't show anything until the driver has been through three stages with it. First a plain opening, where the two sides introduce themselves. Then an authentication exchange based on HDCP 2.2, which ends with both sides holding the same session key. After that comes an encrypted control session for everything that isn't pixels. Pixels travel separately, on a bulk endpoint of their own for each monitor.</p>
<h3>The framing</h3>
<p>Every message starts with a 16 byte header: a direction field, the frame size, a message type, a subtype, an auxiliary value and a sequence number. One type is the opening marker, one is plain initialisation, and one carries the authentication, the encrypted control messages and the video. The auxiliary value means different things for different types. For video it carries padding or fragmentation state, so it can't be treated as a length.</p>
<p>Control messages go out on one endpoint and replies come back on another. The reply endpoint always has a request waiting, because replies can arrive tightly packed and some are lost if there's a gap between reads.</p>
<h3>The authentication</h3>
<p>The dock behaves as an HDCP 2.2 receiver and the driver as the transmitter. It's the standard exchange. The driver sends its first random value and the dock answers with its certificate. The driver checks it and sends a fresh master key wrapped with the dock's public key, and the two sides prove they derived the same keys. A locality check follows, where the dock has to answer within a time limit, and then the session key is exchanged.</p>
<p>The dock is also a repeater, because monitors hang off it, so there's a second round for the devices downstream. The driver verifies the dock's list of receivers and sends back an acknowledgement made from half of a verification value. It has to be the right half. Sending the wrong one was my longest-running bug, because everything else still checked out and the dock simply went quiet afterwards.</p>
<p>None of this is secret. It's the public HDCP specification, applied to a USB dock.</p>
<h3>The encryption</h3>
<p>What's DisplayLink's own is how the session key is used afterwards.</p>
<ul>
<li>The key isn't used as it comes out of HDCP. A fixed DisplayLink value is mixed into it first, and the result is the control key</li>
<li>Control messages are encrypted with AES in counter mode, using that key</li>
<li>Each message ends with a 16 byte tag made with AES-CMAC. The tag covers a value derived from the session, the message's sequence number and the encrypted bytes, so it's encrypt-then-MAC</li>
<li>Replies are checked the same way before anything inside them is looked at</li>
</ul>
<p>Inside each encrypted message there's a small header of its own, with a message id, a subcommand and a counter. The messages cover checking which monitors are plugged in, reading their EDID, setting modes, creating and moving the cursor, and a heartbeat.</p>
<p>Before the encrypted part, the driver has to send a set of plain messages that restate the authentication values for this session. Skipping those was the other thing that kept the dock silent. Replaying a recording of an old session doesn't work either, even when it matches byte for byte, because the dock only accepts what belongs to the session it's actually in.</p>
<h2 id="mode">Setting a mode</h2><ul>""" + "".join([
        fact("Each connector has a primary plane, a cursor plane, a CRTC, an encoder and a channel for reading the monitor's EDID.", DOC),
        fact("A mode is sent to the dock as a timing plus two control words describing sync polarity and the video identification code.", DOC),
        fact("Modes beyond a dock's per-connector or dock-wide pixel rate limits are refused.", DOC),
        fact("Atomic commits record the wanted state and wake an ordered control queue. USB transfers are not issued from the atomic callback, and failed control transfers are retried.", DOC),
    ]) + """</ul>
<p>The mode itself travels in the encrypted control session described above. The first picture after a mode is set starts with the decoder's set-up information and some training data, and if that can't be built completely, nothing is sent.</p>
<h2 id="pictures">Sending pictures</h2>
<p>The dock can't scan out a buffer in the computer's memory, so the computer compresses each frame and sends it over USB. Two of the steps below are the parts I've held back, and they're marked.</p>
<h3>Taking a snapshot</h3>
<p>The driver copies the framebuffer into a private snapshot, so what gets encoded can't change underneath it. It does this a strip at a time and works out a hash of each strip as it copies.</p>
<h3>Changing the colours</h3>
<p>The screen isn't encoded as red, green and blue. Two of the channels are the differences between blue and green, and between red and green. The third is a brightness value made from green plus a quarter of those two differences. Everything is scaled up by 64 so it stays whole numbers. When a difference is negative the shift rounds towards negative infinity, and that detail matters, because getting it wrong shifts colours very slightly and still looks plausible.</p>
<p>The colour channels are not shrunk. Many video formats keep fewer colour pixels than brightness pixels, but that smears coloured text, so each pixel keeps all three values.</p>
<h3>The block transform (held back)</h3>
<p>Each 8 by 8 block goes through a Haar transform, three levels deep. At each level every pair of neighbours is replaced by their sum and their difference, first along the rows and then down the columns. That splits the block into a smaller blurred copy plus three sets of differences: horizontal, vertical and diagonal. The next level works on the blurred copy only.</p>
<p>The result is 64 numbers per channel. The first is the average of the whole block. Then come the three coarsest sets of differences, then the next level, then the finest. On the flat areas of a desktop almost every difference is zero, which is why the finest ones come last. The numbers are divided by 64 at the end to undo the scaling.</p>
<p>In the published code, <code>transform()</code> in <code>video/haar/transform.rs</code> now logs an error and returns "not supported". Without it the driver can't encode a picture, so it can't show your desktop.</p>
<h3>Making the numbers smaller</h3>
<p>Each number is divided by a power of two, which is done with shifts. Averages use a bigger step for colour than for brightness, and the finest colour differences use bigger steps than the coarse ones. Rounding is to the nearest value, with halves going up, and that applies to negatives too.</p>
<h3>Writing them out</h3>
<p>The numbers are written with a variable length code that sends common values in fewer bits.</p>
<ul>
<li>Zero is a single bit</li>
<li>Anything else is written as how many bits it needs, as a run of ones, then a closing zero, then the bits of the value and a sign</li>
<li>Each block says where its last non-zero number is, so the zeros after it aren't sent at all</li>
<li>The biggest category leaves out its closing zero, which means the decoder has to know the ceiling, and if it's wrong it quietly loses sync</li>
<li>Brightness and colour have different ceilings</li>
<li>At ten bits per channel every value is four times larger, so every ceiling goes up by two categories. If you forget, smooth gradients look perfect and every sharp edge is slightly wrong</li>
</ul>
<p>Different dock generations also disagree about the order of the bits inside a value. The two spellings are the same length, so you get records of exactly the right size that turn into noise. A flat patch can't tell them apart, because its bits are all zero.</p>
<h3>Packing strips into records</h3>
<p>The screen is cut into strips 64 pixels wide and 16 tall, and each strip is encoded on its own. Strips are packed into records that are never bigger than 4096 bytes and are aligned to 16. The header says which monitor the record is for, which half of the strip pair, how much padding there is and the sequence number. A strip is never split over two records.</p>
<p>Records are joined into a logical frame and sent in USB requests, where only the last request may be short. USB request boundaries don't line up with record boundaries, so the dock has to be given them in order.</p>
<h3>Choosing what to send (held back)</h3>
<p>Without this part every change is a whole screen again, which is far too much for USB. It's mostly in <code>video.rs</code> and <code>drm_sink/scanout.rs</code>, and this is how it works.</p>
<ol>
<li>Every strip has a hash, made while copying the snapshot</li>
<li>The driver keeps the hashes of the last frame the dock accepted</li>
<li>After a change, a strip is chosen if its hash differs, and chosen strips go out in the order they sit on the screen</li>
<li>If nothing differs, nothing is sent, and the sequence number doesn't even advance</li>
</ol>
<p>The compositor tells the kernel which rectangles changed, but I don't rely on that alone. A newer commit can replace one that never got sent, and its rectangles would be lost. Comparing against what the dock really received can't miss it, and a failed submission just leaves those strips different so they get chosen again next time.</p>
<p>A few other things come with it.</p>
<ul>
<li><strong>Several buffers inside the dock.</strong> A change has to reach each one, so every strip keeps a count of the sends it still owes and a repeat of the same frame is queued until the count reaches zero. When the desktop goes idle the remaining sends happen anyway. The strip is only encoded once, because the encoded copy is reused</li>
<li><strong>A full frame when the dock's picture is undefined.</strong> That's after a mode set, after a reconnection, or after a colour setting changes. After that first frame only changes go out</li>
<li><strong>A few extra repaints after the first frame.</strong> The dock's links take a moment to settle and the picture can stay stuck without them. They're limited in number so they can't loop</li>
<li><strong>Scattered changes are turned into rectangles of strips</strong> to keep the bookkeeping cheap, so the cost follows the strips actually touched and not the size of the screen</li>
<li><strong>Encoded strips are cached.</strong> If a strip's pixels and colour setting haven't changed, its old bytes are used again</li>
</ul>
<h3>Frames and workers</h3><ul>""" + "".join([
        fact("Two connectors may share one bulk video endpoint.", DOC),
        fact("Encoding and USB submission run on a separate worker for each connector.", DOC),
    ]) + """</ul>
<h3>How I checked it</h3>
<p>An encoder and a decoder written by the same person share the same mistakes, and agree with each other perfectly. So I checked against recordings of what the vendor's software sent, and against a second implementation written a different way. That included the awkward cases: the largest values, padding, odd screen sizes, the record limit, and two monitors at once.</p>
<h2 id="whats-missing">What's held back, and why</h2>
<p>Two parts of the driver aren't published, and both are described above.</p>
<ul>
<li><strong>The block transform.</strong> It's the step between reading a block of pixels and compressing the numbers that describe it. Without it the driver can't encode a picture</li>
<li><strong>Choosing which parts of the screen to send.</strong> It's the step that works out which pieces need encoding and sending again after something changes. Without it every update is treated as a whole frame</li>
</ul>
<p>The rest of the driver is published, including dock detection, mode setting, the cursor, colour management and the code that frames data for the dock.</p>
<p>I'm holding these two back only because of Synaptics' legal threats and because I can't fight them on an even footing. Leaving them out isn't an admission that they, or anything else in Vino, infringe any patent. The patents Synaptics rely on are public: <a href="https://lwn.net/images/pdf/GB2484736.pdf">GB2484736</a> and <a href="https://lwn.net/images/pdf/GB2485613.pdf">GB2485613</a>.</p>
<h2 id="faster">Making it work faster</h2>
<p>The kernel is built without floating-point or SIMD registers, because saving them on every system call would be slow. When C code in the kernel wants to use SIMD, it switches the registers on for a short stretch and then off again. Rust code can't do that yet: the compiler won't let a Rust kernel function turn on features like AVX2. That matters for anything that has to move a lot of pixels, like compressing a screen.</p>
<p>Two changes are needed, one in LLVM, the compiler Rust is built on, and one in Rust itself.</p>
<p>At the moment the way a function hands decimal numbers and vectors to another function depends on which SIMD features that function switches on. A function using AVX2 and one that isn't disagree about where to put them, so a call between the two goes wrong without any warning. My change lets a whole program say "use the kernel's convention everywhere", where those values go in ordinary registers, so it no longer matters what a function does inside.</p>
<p>With that guaranteed, Rust can safely let a kernel function turn on AVX2, or the Arm equivalent.</p>
<p>This now works. With both changes, an AVX2 version of my encoder, the part I haven't published, runs inside the kernel. Playing a 4K video clip on a DL-7000 dock in 8-bit colour, it takes about 60 million CPU cycles per frame, down from about 100 for the plain version, which is roughly 40% less. The output is byte for byte the same as before. I measured that on a Ryzen 9 5900HX. On a newer Zen 4 machine, AVX-512 didn't help any further.</p>
<p>The first piece is already up for review: <a href="https://github.com/llvm/llvm-project/pull/254917">a fix in LLVM</a> for a bug that's independent of everything else. The rest of the LLVM change comes next.</p>
<p>The Rust side is harder. I wrote it with AI assistance, and Rust's policy doesn't accept that for compiler code generation, however carefully it's reviewed. So I'm looking for someone with Rust compiler experience who'd be willing to help get it into Rust properly, which will probably mean writing that part by hand. If that's you, please <a href="contact.html">get in touch</a>. I can't say when or whether any of this will be accepted.</p>
<p>This builds on earlier work in LLVM and Rust by other people, who are credited in the proposals.</p>
<h2 id="kwin">Telling the driver what changed</h2>
<p>A USB dock has to compress every frame and send it down a cable, so it matters a lot how much of the screen it's told has changed. KWin, KDE's compositor, currently tells the kernel that the whole screen changed on every frame, even when all that moved was a blinking cursor. A driver like Vino then does the work for the full frame each time.</p>
<p>I've opened two merge requests with KDE to improve that. <a href="https://invent.kde.org/plasma/kwin/-/merge_requests/10663">The first</a> makes KWin report the part of the screen that really changed, and takes care to stay correct when frames are merged or dropped along the way. <a href="https://invent.kde.org/plasma/kwin/-/merge_requests/10700">The second</a> stops an animation on one monitor from making every other monitor redraw, which on a USB display also costs an encode and a transfer of a frame that hasn't changed.</p>
<p>Neither is merged yet, and it's for KDE to decide whether they're right for KWin. They'd help any driver that cares about what changed, not just mine.</p>
""",
    "fighting-back": f"""
<p>I dispute what Synaptics are alleging, and I believe these two patents should never have been
granted.</p>
<p>On 4 December I sent Synaptics, and onsemi who are buying them, a last email asking them to reconsider first. I asked for a written commitment not to pursue Vino, or the people who develop and use it, under those two patents, for example a royalty-free licence or a covenant not to sue. The deadline was Friday 18 December. It passed without a reply. The email is
<a href="https://lists.freedesktop.org/archives/dri-devel/2026-December/622981.html">on the dri-devel mailing list</a>.</p>
<p>On 21 December I filed two requests with the UK Intellectual Property Office for its opinion on whether
GB2484736 and GB2485613 are valid. It cost £250 a patent, so £500 altogether. What I filed, and what happens next, is on {a("filings.html", "the filings page")}.</p>
<p>I've also written to my MP and MSPs, and my MP has written to the minister responsible for
intellectual property.</p>
""" ,
    "filings": f"""
<p>On 21 December 2026 I filed two requests with the UK Intellectual Property Office (IPO), asking for its opinion on whether two patents are valid. I did it myself, without a lawyer, and it cost £250 for each. This page has what I filed, and what happens next.</p>
<h2>The two patents</h2>
<ul>
<li><strong>GB2485613 B</strong>, "Display control device". Owner: DisplayLink (UK) Limited. Filed 22 November 2010. My reference: VINO-613. IPO opinion number: 26/26</li>
<li><strong>GB2484736 B</strong>, "Image generation". Owner: DisplayLink (UK) Limited. Filed 22 October 2010. My reference: VINO-736. IPO opinion number: 27/26</li>
</ul>
<p>The IPO register shows J A Kemp LLP as DisplayLink's address for service on both.</p>
<h2>What an opinion is</h2>
<p>An opinion is a view from an examiner at the IPO on a question about a patent. It isn't legally binding, and it's a lot cheaper and quicker than going to court. If an opinion finds that a patent isn't valid because it isn't new, or because it's obvious, the IPO can go on to revoke it, though the owner gets a chance to respond or amend it first.</p>
<h2>What I'm asking</h2>
<p>Both requests are about validity only. I'm not asking the IPO about infringement.</p>
<ul>
<li><strong>GB2485613.</strong> Storing compressed display data and decompressing it each time the screen is refreshed was already known, including from DisplayLink's own earlier work. I'm asking whether the patent is new, and whether it involves an inventive step</li>
<li><strong>GB2484736.</strong> Sending image tiles coded with the Haar transform, which is a simple way of compressing images, as positioned groups was an obvious combination of things that had already been published. I'm asking whether the patent involves an inventive step</li>
</ul>
<p>The statements have the detail, and you can read them in full on this site.</p>
<h2>Read what I filed</h2>
<p>Each request has a Form 17, which is the IPO's form, and a statement, which sets out the reasons. The statements are set out here as web pages, with a contents list, so you can jump to a section or link to a numbered paragraph. The wording is exactly as filed. The PDFs are the filed versions.</p>
<ul>
<li><strong>GB2485613</strong> (display control device): {a(statement_href("GB2485613"), "read the statement")}, or the PDFs: <a href="filings/GB2485613%20statement.pdf">statement</a>, <a href="filings/GB2485613%20Form%2017%20%28redacted%29.pdf">Form 17 (redacted)</a></li>
<li><strong>GB2484736</strong> (image generation): {a(statement_href("GB2484736"), "read the statement")}, or the PDFs: <a href="filings/GB2484736%20statement.pdf">statement</a>, <a href="filings/GB2484736%20Form%2017%20%28redacted%29.pdf">Form 17 (redacted)</a></li>
</ul>
<p>I've taken my home address, phone number and the payment references out of the forms, and replaced my signature with a note that it was signed. Nothing else is changed</p>
<h2>Documents relied on</h2>
<p>These are the documents each statement relies on. Patent documents link to Espacenet. A few are copyright papers, so I haven't put them online and I asked the IPO not to either. They're cited so you can find them yourself.</p>
<h3>GB2485613</h3>
<ul>{patent_docs(DOCS_613)}{papers(PAPERS_613)}</ul>
<h3>GB2484736</h3>
<ul>{patent_docs(DOCS_736)}{papers(PAPERS_736)}</ul>
<h2>What happens next</h2>
<ul>
<li>The IPO has sent copies of the requests to the interested parties</li>
<li>Observations on either request can be filed until 19 January 2027</li>
<li>If any are, I have until 2 February 2027 to reply</li>
<li>An opinion normally follows within about three months of the request</li>
</ul>
<p>Both requests were listed on 22 December 2026, and they're on {a(OPINIONS, "the IPO's list of 2026 requests")}. That means the IPO has accepted them, not that it has decided anything.</p>
<p>Anyone who files observations has to send a copy to me and to the patent holder. My email address is on the <a href="contact.html">contact page</a>.</p>
<p>If you know of anything relevant that was published before October 2010, I'd really like to hear about it, so please <a href="contact.html">get in touch</a>.</p>
<p>If you'd like to help with the costs, there's more on the {a("support.html", "support page")}.</p>
""",
    "support": """
<p>First of all, thank you for even looking at this page.</p>
<p>Vino started as a hobby: I wanted a dock I own to work properly on Linux. I'm not a company, and
I don't have a legal team or a budget for one. I can manage the £500 for the IPO, but I can't afford
expensive lawyers or a fight in court, so I'm not facing this on an even footing.</p>
<p>If you'd like to chip in, you can do that at
<a href="https://buymeacoffee.com/FireBurn">buymeacoffee.com/FireBurn</a>. It would go on:</p>
<ul>
<li>legal advice or representation, if this goes any further</li>
<li>translations and copies of evidence</li>
<li>carrying on with Vino</li>
</ul>
<p>Please only give what you can comfortably spare. There's no obligation at all, and it doesn't buy
anything or give anyone a say in the dispute. If you can't, that's completely fine. I'm really
grateful that you took the time to read about it.</p>
<h2>Words of encouragement</h2>
<p>Lots of people have left a message along with their support, and it's meant more than I can say. Here are a few. They're anonymous and lightly trimmed, and they're other people's words rather than mine</p>
<ul class="quotes">
<li>Thanks for not backing down</li>
<li>Keep fighting the good fight. Thanks for what you do</li>
<li>Thank you for the work on Vino</li>
<li>Thanks for the awesome work on Vino. I really hope you succeed upstreaming the driver</li>
<li>Thank you for upholding tech users' rights</li>
<li>This is my attempt at giving back to a developer that is making the world a better place</li>
<li>I'm constantly fighting my DisplayLink dock in Bazzite and support everyone trying to make my life easier!</li>
<li>Having a Linux driver for this would be absolutely excellent</li>
<li>Using the very same dock and would love for it to work on Linux-based systems</li>
<li>If this is open, it needs to stay open!</li>
<li>Information wants to be free</li>
<li>Nil illegitimi carborundum</li>
<li>Take care and good luck, you're fighting the good fight!</li>
<li>Thanks for caring about us</li>
<li>Thank you so much for what you do with Vino. I really hope it pans out. I have a Dell docking station that requires the DisplayLink binary blob, and this would be a huge deal for the entire free software community, so I wish you all the best in this battle</li>
<li>Thanks for not shutting up</li>
<li>Thanks for communicating the issue and standing up. May the compiler (and portage) be with you when you emerge -v vino</li>
</ul>
<p>I haven't included names or anything that could identify anyone. If you left a message and you'd rather it wasn't here, or you'd like it taken out later, just <a href="contact.html">tell me</a> and I'll remove it</p>
<h2>If you own one of these docks or monitors</h2>
<p>If you have a DisplayLink dock, I'd really like to hear from you. I'd be especially interested if you have a USB monitor with DisplayLink inside it. Hearing how Vino behaves on other people's hardware is the best way to find out what works and what doesn't</p>
<p>To check what you have, plug the dock or monitor in and run this in a terminal:</p>
<pre><code>lsusb -d 17e9:</code></pre>
<p>The Vino driver looks for USB devices from vendor <code>17e9</code>, which is DisplayLink's, with a DL3 display interface. It supports three hardware families: Ella (DL-3x00), Ridge (DL-6xxx) and Navarro (DL-7000). If a line comes back, or you know your dock or monitor has one of those chips, please get in touch</p>
<p>When you <a href="contact.html">write to me</a>, it helps to include:</p>
<ul>
<li>the make and model of the dock or monitor</li>
<li>the output of the command above</li>
<li>what distribution and kernel you run</li>
</ul>
<p>I'll tell you honestly whether Vino is likely to work with yours. I can't promise it will, and I'm not asking you to do anything beyond telling me what you have</p>
<p>Cheers<br>Mike</p>
""",
    "news": "<h2>Articles</h2><ul class=\"timeline\">" + "".join(
        f"<li>{a(url, title)}<br><span class=\"src\">{pub}, {date}</span></li>" for title, pub, date, url in [
            ("Synaptics patent claims stop work on DisplayLink drivers", "LWN.net", "10 November 2026", LWN),
            ("Open-Source DisplayLink Driver Developer Pushes Back Against Synaptics", "Linuxiac", "9 December 2026",
             "https://linuxiac.com/open-source-displaylink-driver-developer-pushes-back-against-synaptics/"),
            ("He Built an Open Source DisplayLink Driver. Synaptics Wants It Gone. He Says He's Done Nothing Wrong", "It's FOSS",
             "7 December 2026", "https://itsfoss.com/news/vino-is-back-exclsuive/"),
            ("Open-Source Developer Stands Up Against Synaptics Legal Threats For DisplayLink Driver", "Phoronix",
             "5 December 2026", "https://www.phoronix.com/news/Vino-Driver-Redacted-Back"),
            ("Vino DisplayLink driver returns with redacted code as developer challenges Synaptics patents", "FOSSWire",
             "5 December 2026", "https://fosswire.org/news/vino-displaylink-driver-returns-with-redacted-code-as-develo"),
            ("The AI-Assisted Linux Driver for DisplayLink Gets Legal Notice", "It's FOSS", "11 November 2026",
             "https://itsfoss.com/news/synaptics-vino-fiasco/"),
            ("Synaptics Hits Open-Source Linux Driver Vino With Cease-and-Desist Over DisplayLink Patents",
             "Gadget Review (via Yahoo)", "10 November 2026",
             "https://tech.yahoo.com/computing/articles/synaptics-hits-open-source-linux-151911998.html"),
            ("Synaptics sends cease-and-desist order to creator of open-source DisplayLink driver, dares him to publicize its threats",
             "Tom's Hardware (via Yahoo)", "9 November 2026",
             "https://tech.yahoo.com/ai/claude/articles/synaptics-sends-cease-desist-order-110000800.html"),
            ("Synaptics threatens developer who used Claude AI to create open-source DisplayLink driver", "VideoCardz",
             "9 November 2026", "https://videocardz.com/newz/synaptics-threatens-developer-who-used-claude-ai-to-create-open-source-displaylink-driver"),
            ("Synaptics Appears To Use Legal Threats To Block Open-Source DisplayLink Driver", "Phoronix",
             "4 November 2026", PHX),
            ("Experimental, Reverse-Engineered &amp; AI Assisted Rust Driver Targets Modern DisplayLink Hardware", "Phoronix",
             "17 June 2026", "https://www.phoronix.com/news/Experimental-Vino-DRM-Driver"),
        ]) + "</ul><h2>Videos</h2><ul class=\"timeline\">" + "".join(
        f"<li>{a(url, title)}<br><span class=\"src\">{pub}, {date}</span></li>" for title, pub, date, url in [
            ("This Dev Is Going To War With Synaptics", "Brodie Robertson (YouTube)", "9 December 2026",
             "https://www.youtube.com/watch?v=G71Z_DNLWgo"),
            ("A Linux Driver Was All It Took to Get Legal Threats", "SavvyNik (YouTube)", "6 December 2026",
             "https://www.youtube.com/watch?v=GcuTKt_tNys"),
            ("The Linux DisplayLink Driver Is Back, With Two Parts Missing", "Mr and Mrs Linux (YouTube)", "6 December 2026",
             "https://www.youtube.com/watch?v=0iZQK-Xlaio"),
            ("A Developer Wrote a Linux Driver. Synaptics Sent 125 Patents to Kill It", "Context md (YouTube)",
             "26 November 2026", "https://www.youtube.com/watch?v=gV428Xkxrbw"),
            ("A Developer Wrote a Linux Driver for Your USB Dock. Synaptics Sent 125 Patents &amp; Made Him Delete It",
             "Macro Lens (YouTube)", "23 November 2026", "https://www.youtube.com/watch?v=KLaaFWgJxxQ"),
            ("This Linux Driver Just Got A Cease &amp; Desist", "Brodie Robertson (YouTube)", "15 November 2026",
             "https://www.youtube.com/watch?v=YfpxV1hbStk"),
        ]) + "</ul>",
    "contact": f'<p>I\'d be happy to hear from you. You can email me at <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>',
}


CSS = """:root{color-scheme:light dark;--a:#8a1c3c}@media(prefers-color-scheme:dark){:root{--a:#f08aa8}}
body{font:1rem/1.6 system-ui,sans-serif;max-width:42rem;margin:0 auto;padding:1rem}
a{color:var(--a)}nav{display:flex;flex-wrap:wrap;gap:.25rem 1rem;border-bottom:1px solid #8884;padding-bottom:.5rem}
nav [aria-current]{font-weight:700}.timeline li{margin-bottom:1rem}.src{display:block;font-size:.85rem;opacity:.75}
code{overflow-wrap:anywhere}details{margin-top:.5rem}summary{cursor:pointer;color:var(--a)}.mail{border-left:3px solid #8886;padding:.25rem 0 .25rem 1rem;margin:.5rem 0;font-size:.95rem}.mail .hdr{opacity:.75;font-size:.85rem}pre{overflow-x:auto}footer{border-top:1px solid #8884;margin-top:2rem;font-size:.85rem;opacity:.75}.latest{border:1px solid #8886;border-left:4px solid var(--a);border-radius:.25rem;padding:.1rem 1rem;margin:1rem 0;background:#8881}"""

def voice(html):
    """I leave the last full stop off a paragraph."""
    return re.sub(r'\.(?=(?:\s|</a>|</code>|</strong>)*(?:</p>|</li>|<span class="src">|<details>))', "", html)


for slug, title in PAGES:
    nav = "".join(f'<a href="{"./" if s == "index" else s + ".html"}"{" aria-current=page" if s == slug else ""}>{t}</a>'
                  for s, t in PAGES)
    heading = "Vino" if slug == "index" else title
    (OUT / f"{slug}.html").write_text(voice(f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{heading if slug == "index" else title + " · Vino"}</title>
<meta name="description" content="Vino, a Linux driver for DisplayLink DL3 docks."><style>{CSS}{fbnav.CSS}</style></head>
<body>{fbnav.html("vino")}<nav>{nav}</nav><main><h1>{heading}</h1>{BODY[slug]}</main>
<footer><p>{a("https://www.fireburn.co.uk", "fireburn.co.uk")}. All trade marks belong to their owners.
This project is not affiliated with or endorsed by Synaptics or DisplayLink.</p></footer></body></html>
"""))
REPORT = {}
for pn, st in STATEMENTS.items():
    other = [k for k in STATEMENTS if k != pn][0]
    docs = {ref: (label, num) for ref, label, num, _ in st["docs"]}
    h1, toc, article, REPORT[pn] = stmt.render(st["src"], st["pdf"], st["pages"], docs, st["form"], other)
    inner = stmt.page(h1, toc, article, st["pdf"], st["pages"], st["form"], statement_href(other), f"Statement for {other}")
    nav = "".join(f'<a href="{"./" if s == "index" else s + ".html"}"{" aria-current=page" if s == "filings" else ""}>{t}</a>'
                  for s, t in PAGES)
    (OUT / statement_href(pn)).write_text(f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Statement for {pn} · Vino</title>
<meta name="description" content="The statement filed with the UK IPO asking for an opinion on whether {pn} is valid."><style>{CSS}{stmt.CSS}{fbnav.CSS}</style></head>
<body class="stmt">{fbnav.html("vino")}<nav>{nav}</nav><main><h1>{h1}</h1>{inner}</main>
<footer><p>{a("https://www.fireburn.co.uk", "fireburn.co.uk")}. All trade marks belong to their owners.
This project is not affiliated with or endorsed by Synaptics or DisplayLink.</p></footer></body></html>
""")
if "--report" in sys.argv:
    import json
    print(json.dumps(REPORT, indent=1))
for old, anchor in (("whats-missing", "whats-missing"), ("in-full", "pictures")):
    (OUT / f"{old}.html").write_text(
        f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=how-it-works.html#{anchor}">'
        f'<title>Moved</title><a href="how-it-works.html#{anchor}">This page has moved</a>\n')
(OUT / "CNAME").write_text("vino.fireburn.co.uk\n")
(OUT / ".nojekyll").write_text("")
