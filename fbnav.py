"""Shared FireBurn bar: wordmark linking to www.fireburn.co.uk plus a no-JS projects dropdown."""
from html import escape

PROJECTS = [
    ("Vino", "vino"), ("PwdHash", "pwdhash"), ("LochSSH", "lochssh"), ("Get Tae It", "gettaeit"),
    ("RaiForm", "raiform"), ("Gillie", "gillie"), ("KdbTool", "kdbtool"), ("llvm-libc", "libc"),
    ("Overlay", "overlay"), ("OpenRGP", "openrgp"), ("Scalers", "scalers"), ("ggml-xdna1", "npu"),
    ("Quake II RTX", "q2rtx"), ("OpenArmada", "openarmada"), ("NooDL", "noodl"),
]

CSS = """.fbnav { --fb-bg: #faf8f5; --fb-text: #1d1b19; --fb-line: #e4ded6; --fb-accent: #b4430f; --fb-hover: #f0ebe4; position: relative; display: flex; align-items: center; justify-content: space-between; gap: 1rem; margin: 0 0 1rem; padding: .3rem 0; font: 600 1rem/1.4 system-ui, sans-serif; }
@media (prefers-color-scheme: dark) { .fbnav { --fb-bg: #1d1b1a; --fb-text: #eeeae4; --fb-line: #33302d; --fb-accent: #ff8a4c; --fb-hover: #2a2725; } }
.fbnav a { color: var(--fb-text); text-decoration: none; }
.fbnav .fb-logo { font-size: 1.25rem; font-weight: 700; }
.fbnav .fb-logo span { color: var(--fb-accent); }
.fbnav details { position: relative; }
.fbnav summary { cursor: pointer; padding: .35rem .8rem; border: 1px solid var(--fb-line); border-radius: .5rem; background: var(--fb-bg); color: var(--fb-text); list-style: none; }
.fbnav summary::-webkit-details-marker { display: none; }
.fbnav summary::after { content: " \\25BE"; }
.fbnav summary:focus-visible, .fbnav a:focus-visible { outline: 2px solid var(--fb-accent); outline-offset: 2px; }
.fbnav ul { position: absolute; right: 0; z-index: 10; min-width: 12rem; max-height: 70vh; overflow: auto; margin: .3rem 0 0; padding: .3rem; list-style: none; background: var(--fb-bg); border: 1px solid var(--fb-line); border-radius: .6rem; box-shadow: 0 6px 20px rgba(0,0,0,.18); }
.fbnav li { display: block; margin: 0; padding: 0; background: none; border: 0; }
.fbnav ul a { display: block; padding: .35rem .7rem; border-radius: .4rem; font-weight: 500; }
.fbnav ul a:hover { background: var(--fb-hover); }
.fbnav ul a[aria-current] { color: var(--fb-accent); font-weight: 700; }"""


def html(current=None):
    items = "".join(
        f'<li><a href="https://{sub}.fireburn.co.uk"{" aria-current=\"page\"" if sub == current else ""}>{escape(name)}</a></li>'
        for name, sub in PROJECTS)
    return ('<div class="fbnav" role="navigation" aria-label="FireBurn projects">'
            '<a class="fb-logo" href="https://www.fireburn.co.uk">Fire<span>Burn</span></a>'
            f'<details><summary>Projects</summary><ul><li><a href="https://www.fireburn.co.uk">All projects</a></li>{items}</ul></details>'
            '</div>')
