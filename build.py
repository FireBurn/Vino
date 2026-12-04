#!/usr/bin/env python3
"""Write the static pages of vino.fireburn.co.uk."""
import pathlib
import re
import sys

CONTACT = sys.argv[1] if len(sys.argv) > 1 else "mike@fireburn.co.uk"
OUT = pathlib.Path(__file__).parent

LWN = "https://lwn.net/Articles/1102549/"
CORR = "https://lwn.net/images/pdf/synaptics-correspondence-jul-oct-2026.pdf"
AUG = "https://lwn.net/images/pdf/Cease_and_Desist_Notice_Mike_Lothian_08-17-2026.pdf"
OCT = "https://lwn.net/images/pdf/Cease_and_Desist_Notice_Mike_Lothian_10-05-2026.pdf"
RFC1 = "https://lkml.iu.edu/2606.2/03354.html"
RFC2 = "https://lkml.iu.edu/2607.0/05359.html"
V3 = "https://lists.freedesktop.org/archives/dri-devel/2026-August/591537.html"
EXT = "https://lists.freedesktop.org/archives/dri-devel/2026-October/603036.html"
KEMP = "https://lkml.rescloud.iu.edu/hypermail/linux/kernel/2610.1/14966.html"
PHX = "https://www.phoronix.com/news/Synaptics-Blocks-Vino-Driver"

PAGES = [("index", "Home"), ("what-happened", "What happened"), ("how-it-works", "How DL3 docks work"),
         ("whats-missing", "What's missing"),
         ("fighting-back", "Fighting back"), ("support", "Support"), ("news", "In the news"),
         ("contact", "Contact")]


def a(url, text):
    return f'<a href="{url}">{text}</a>'


def entry(date, text, *sources):
    links = ", ".join(a(u, t) for t, u in sources)
    src = f' <span class="src">Source: {links}</span>' if links else ""
    return f"<li><strong>{date}</strong><br>{text}{src}</li>"


def fact(text, source):
    return f'<li>{text} <span class="src">Source: <code>{source}</code></span></li>'


DOC = "Documentation/gpu/vino.rst"

BODY = {
    "index": f"""
<p>Hi, I'm Mike. I had a dock with a DisplayLink chip in it that I wanted to work properly on Linux,
so in my own time I started writing a driver for it. That became Vino, a DRM driver written in Rust
for DisplayLink DL3 USB docks.</p>
<h2>Where things stand</h2>
<p>Synaptics, who own DisplayLink, say Vino infringes two of their UK patents, GB2484736 and
GB2485613. I don't agree, and I'm disputing it.</p>
<p>The code is back up at <a href="https://github.com/FireBurn/Vino">github.com/FireBurn/Vino</a>,
with <a href="whats-missing.html">some parts held back</a>, and there's a full kernel tree on the
<a href="https://github.com/FireBurn/linux/tree/vino"><code>vino</code> branch</a>. Without those parts it
can't encode a picture for now.</p>
<p>I want to be clear about why. The code I'm holding back is code Synaptics have taken issue with,
and I'm only holding it back because of their legal threats and because I can't fight them on an
even footing. It isn't because I think they're right. I don't, and I'm still disputing it.</p>
<p>Thanks for taking the time to read about it. You can see {a("what-happened.html", "what happened")},
{a("fighting-back.html", "what I'm doing about it")} and {a("support.html", "how you can help")}.</p>
<p>Cheers<br>Mike</p>
""" ,
    "what-happened": "<ol class=\"timeline\">" + "".join([
        entry("17 June 2026", "I posted the first Vino patches to the Linux kernel mailing lists as a request for comments, and asked for help with the part I was stuck on.",
              ("mailing list", RFC1)),
        entry("2 July 2026", "I posted version 2.", ("mailing list", RFC2)),
        entry("5 July 2026", "I emailed a Synaptics engineer to tell them what I was working on and to ask if they could give me any pointers.",
              ("correspondence", CORR)),
        entry("20 July 2026", "Someone else at Synaptics replied, saying that DisplayLink is proprietary and protected by patents, including in the UK.",
              ("correspondence", CORR)),
        entry("17 August 2026", "Synaptics sent a cease and desist notice with a list of patents, and asked for a signed undertaking by 28 August.",
              ("notice", AUG), ("LWN", LWN)),
        entry("26 August 2026", "I posted version 3.", ("mailing list", V3)),
        entry("27 August 2026", "I wrote back asking which patents and claims they meant, and how their Open Invention Network (OIN) membership fitted in.",
              ("correspondence", CORR)),
        entry("18 and 19 September 2026", "I hadn't heard anything, so I followed up. Synaptics replied that it would send claim charts and a demand for compensation within two weeks, and that DisplayLink technology is not licensed through OIN.",
              ("correspondence", CORR)),
        entry("5 October 2026", "Synaptics sent claim charts for GB2484736 and GB2485613. It demanded that I stop, identify where the work had been published and to whom it had been supplied, and sign an undertaking by 11 October. It said it would otherwise seek US$25,000, increasing by at least US$25,000 a week, and an injunction.",
              ("notice", OCT)),
        entry("6 and 7 October 2026", "I was on holiday, so I asked for more time and offered to pause public work on the encoding code named in the charts while we talked. Synaptics extended the deadline to 18 October and said it would not grant a licence.",
              ("correspondence", CORR), ("mailing list", EXT)),
        entry("14 October 2026", "J A Kemp LLP wrote to me on behalf of Synaptics. I replied the same day, saying that I do not accept that I have infringed either patent and that I do not accept the patents are valid.",
              ("my reply, with attachments", KEMP)),
        entry("October 2026", "LWN reported that OIN had concluded its protection did not extend to this work because codecs fall outside its Linux System Definition.",
              ("LWN", LWN)),
        entry("By 4 November 2026", "The Vino repository had been taken down.", ("Phoronix, 4 November", PHX), ("LWN", LWN)),
        entry("December 2026", "I put the code back up with some parts held back.", ("GitHub", "https://github.com/FireBurn/Vino")),
    ]) + "</ol>",
    "how-it-works": """
<p>Here's a quick tour of what the computer's side of things does. I've stuck to the outline, and
each point names the file in the Vino source it comes from.</p>
<h2>Finding the dock</h2><ul>""" + "".join([
        fact("The driver binds to any device from vendor <code>17e9</code> with a DL3 display interface (class <code>ff</code>, subclass 0, protocol 3), not to a list of product IDs.", DOC),
        fact("Three hardware families are supported: Ella (DL-3x00), Ridge (DL-6xxx) and Navarro (DL-7000).", DOC),
        fact("The family is read from a vendor descriptor in the dock's USB configuration, so it is known when the device is probed. A dock of an unsupported family is declined by name.", DOC),
        fact("The number of connectors comes from how many video endpoints the device exposes.", DOC),
    ]) + "</ul><h2>Setting a mode</h2><ul>" + "".join([
        fact("Each connector has a primary plane, a cursor plane, a CRTC, an encoder and a channel for reading the monitor's EDID.", DOC),
        fact("A mode is sent to the dock as a timing plus two control words describing sync polarity and the video identification code.", DOC),
        fact("Modes beyond a dock's per-connector or dock-wide pixel rate limits are refused.", DOC),
        fact("Atomic commits record the wanted state and wake an ordered control queue. USB transfers are not issued from the atomic callback, and failed control transfers are retried.", DOC),
    ]) + "</ul><h2>Sending frames</h2><ul>" + "".join([
        fact("The dock cannot scan out a buffer in the computer's memory, so frames are compressed by the computer and sent over USB bulk transfers.", DOC),
        fact("Two connectors may share one bulk video endpoint.", DOC),
        fact("Encoding and USB submission run on a separate worker for each connector.", DOC),
    ]) + "</ul>",
    "whats-missing": """
<p>Two parts of the driver aren't published. Here's what they're for and what you lose without them.
I've deliberately not described how to write them.</p>
<h2>The block transform</h2>
<ul>
<li>It's the step in the video encoder between reading a block of pixels and compressing the numbers that describe it.</li>
<li>Without it the driver can't encode a picture, so it can't show your desktop.</li>
<li>In the code, <code>transform()</code> in <code>video/haar/transform.rs</code> now logs an error and returns "not supported".</li>
</ul>
<h2>Choosing which parts of the screen to send</h2>
<ul>
<li>It's the step that works out, after something on screen changes, which pieces need to be encoded and sent again.</li>
<li>Without it every update is treated as a whole frame, which would be much more work even if the rest were there.</li>
<li>It was mostly in <code>video.rs</code> and <code>drm_sink/scanout.rs</code>.</li>
</ul>
<h2>What's still there</h2>
<p>The rest of the driver is published, including dock detection, mode setting, the cursor, colour
management and the code that frames data for the dock.</p>
<h2>Why</h2>
<p>I'm holding these back only because of Synaptics' legal threats and because I can't fight them on
an even footing. Leaving them out isn't an admission that they, or anything else in Vino, infringe
any patent. The patents Synaptics rely on are public:
<a href="https://lwn.net/images/pdf/GB2484736.pdf">GB2484736</a> and
<a href="https://lwn.net/images/pdf/GB2485613.pdf">GB2485613</a>.</p>
""",
    "fighting-back": """
<p>I dispute what Synaptics are alleging, and I believe these two patents should never have been
granted.</p>
<p>I'm getting ready to ask the UK Intellectual Property Office for its opinion on whether
GB2484736 and GB2485613 are valid. It costs £250 a patent, so £500 altogether.</p>
<p>I've also written to my MP and MSPs, and my MP has written to the minister responsible for
intellectual property.</p>
""" ,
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
<p>Cheers<br>Mike</p>
""",
    "news": "<ul class=\"timeline\">" + "".join(
        f"<li>{a(url, title)}<br><span class=\"src\">{pub}, {date}</span></li>" for title, pub, date, url in [
            ("Synaptics patent claims stop work on DisplayLink drivers", "LWN.net", "10 November 2026", LWN),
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
        ]) + "</ul>",
    "contact": f'<p>I\'d be happy to hear from you. You can email me at <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>',
}

CSS = """:root{color-scheme:light dark;--a:#8a1c3c}@media(prefers-color-scheme:dark){:root{--a:#f08aa8}}
body{font:1rem/1.6 system-ui,sans-serif;max-width:42rem;margin:0 auto;padding:1rem}
a{color:var(--a)}nav{display:flex;flex-wrap:wrap;gap:.25rem 1rem;border-bottom:1px solid #8884;padding-bottom:.5rem}
nav [aria-current]{font-weight:700}.timeline li{margin-bottom:1rem}.src{display:block;font-size:.85rem;opacity:.75}
code{overflow-wrap:anywhere}footer{border-top:1px solid #8884;margin-top:2rem;font-size:.85rem;opacity:.75}"""

def voice(html):
    """I leave the last full stop off a paragraph."""
    return re.sub(r'\.(?=(?:\s|</a>|</code>|</strong>)*(?:</p>|</li>|<span class="src">))', "", html)


for slug, title in PAGES:
    nav = "".join(f'<a href="{"./" if s == "index" else s + ".html"}"{" aria-current=page" if s == slug else ""}>{t}</a>'
                  for s, t in PAGES)
    heading = "Vino" if slug == "index" else title
    (OUT / f"{slug}.html").write_text(voice(f"""<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{heading if slug == "index" else title + " · Vino"}</title>
<meta name="description" content="Vino, a Linux driver for DisplayLink DL3 docks."><style>{CSS}</style></head>
<body><nav>{nav}</nav><main><h1>{heading}</h1>{BODY[slug]}</main>
<footer><p>{a("https://www.fireburn.co.uk", "fireburn.co.uk")}. All trade marks belong to their owners.
This project is not affiliated with or endorsed by Synaptics or DisplayLink.</p></footer></body></html>
"""))
(OUT / "CNAME").write_text("vino.fireburn.co.uk\n")
(OUT / ".nojekyll").write_text("")
