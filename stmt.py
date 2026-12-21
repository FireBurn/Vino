"""Set a filed statement out as a web page without changing its wording."""
import html
import pathlib
import re

HERE = pathlib.Path(__file__).parent

CSS = """
body.stmt{max-width:68rem}
.stmt .banner{border:1px solid #8886;border-left:4px solid var(--a);border-radius:.25rem;padding:.25rem 1rem;margin:1rem 0;background:#8881}
.stmt .layout{display:block}
.stmt .toc-d{display:none}
.stmt .toc-m{margin:1rem 0;border:1px solid #8886;border-radius:.25rem;padding:.5rem 1rem}
.stmt .toc ol{list-style:none;padding-left:0;margin:.25rem 0}.stmt .toc ol ol{padding-left:1rem}
.stmt .toc li{margin:.15rem 0}.stmt .toc a{text-decoration:none}.stmt .toc a:hover{text-decoration:underline}
@media(min-width:62rem){
.stmt .layout{display:grid;grid-template-columns:16rem minmax(0,1fr);gap:2.5rem}
.stmt .toc-m{display:none}
.stmt .toc-d{display:block;position:sticky;top:1rem;align-self:start;max-height:calc(100vh - 2rem);overflow:auto;font-size:.85rem;line-height:1.4;padding-right:.5rem}
}
.stmt article{min-width:0}
.stmt article p,.stmt article li{max-width:46rem}
.stmt h1{font-size:1.6rem;line-height:1.25}
.stmt article h2{margin-top:2.5rem;border-bottom:1px solid #8884;padding-bottom:.25rem;scroll-margin-top:1rem}
.stmt article h3{margin-top:1.75rem;scroll-margin-top:1rem}
.stmt article [id]{scroll-margin-top:1rem}
.stmt .pn{font-weight:700;text-decoration:none;color:inherit;margin-right:.1rem}
.stmt .pn:hover{color:var(--a);text-decoration:underline}
.stmt p:target{background:#ffd54f55;border-radius:.25rem;outline:.4rem solid #ffd54f55}
.stmt .hl{opacity:0;margin-left:.4rem;text-decoration:none;font-weight:400}
.stmt h2:hover .hl,.stmt h3:hover .hl,.stmt .hl:focus{opacity:.7}
.stmt .dref{text-decoration:underline dotted}
.stmt .tw{overflow-x:auto;margin:1rem 0}
.stmt table{border-collapse:collapse;font-size:.9rem}
.stmt th,.stmt td{border:1px solid #8885;padding:.35rem .6rem;vertical-align:top;text-align:left}
.stmt th{background:#8882}
.stmt th:first-child,.stmt td:first-child{white-space:nowrap}
.stmt tr:target td{background:#ffd54f55}
.stmt td:target{background:#ffd54f55}
"""

ESP = "https://worldwide.espacenet.com/patent/search?q=pn%3D"


def _slug(num):
    return num.replace(".", "-")


def _tokens(s):
    return re.split(r"(<[^>]+>)", s)


def render(src, pdf, pages, docs, form_pdf, other):
    """Return (h1, toc_html, article_html, report) for one statement."""
    b = (HERE / src).read_text()
    report = {}

    m = re.match(r"\s*<h1[^>]*>(.*?)</h1>", b, re.S)
    h1 = re.sub(r"\s+", " ", m.group(1)).strip()
    b = b[m.end():]

    b = b.replace('<span class="sig">Mike Lothian</span>', "Mike Lothian")

    # The "N.N text" paragraphs get an anchor on their number
    ids = set()

    def para(mo):
        num = mo.group(1)
        ids.add("p" + _slug(num))
        return f'<p id="p{_slug(num)}"><a class="pn" href="#p{_slug(num)}">{num}</a>'

    b = re.sub(r"<p>(\d+(?:\.\d+)+)(?=\s)", para, b)
    report["numbered paragraphs"] = len(ids)

    # Headings: numbered ones get a stable id, all get a link to themselves
    toc = []
    sect_ids = set()

    def head(mo):
        lvl, rid, inner = mo.group(1), mo.group(2), mo.group(3)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", inner)).strip()
        nm = re.match(r"(\d+(?:\.\d+)*)\.?\s", text)
        hid = rid
        if nm:
            hid = "s" + _slug(nm.group(1))
            sect_ids.add(nm.group(1))
        toc.append((int(lvl), hid, text))
        return f'<h{lvl} id="{hid}">{inner}<a class="hl" href="#{hid}" aria-label="Link to this heading">#</a></h{lvl}>'

    b = re.sub(r'<h([23]) id="([^"]+)">(.*?)</h\1>', head, b, flags=re.S)

    # Document tables: an id on each row's reference, Espacenet links on patent numbers
    refs = {}
    linked = []

    def row(mo):
        ref, rest = mo.group(1), mo.group(2)
        if not re.fullmatch(r"[DE]\d{1,2}", ref):
            return mo.group(0)
        cell = re.match(r"\s*<td>(.*?)</td>", rest, re.S)
        if cell:
            plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cell.group(1))).strip()
            refs[ref] = plain
            if ref in docs:
                label, pn = docs[ref]
                if label in cell.group(1):
                    new = cell.group(1).replace(label, f'<a href="{ESP}{pn}">{label}</a>', 1)
                    rest = rest.replace(cell.group(1), new, 1)
                    linked.append(ref)
        return f'<td id="doc-{ref}">{ref}</td>{rest}'

    b = re.sub(r"<td>([^<]+)</td>(\s*<td>.*?</tr>)", row, b, flags=re.S)
    report["document rows"] = len(refs)
    report["espacenet links"] = len(linked)
    report["espacenet missed"] = sorted(set(docs) - set(linked))
    b = b.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")

    # Cross-references in running text
    seen = {"para": [], "sect": [], "doc": set()}
    paras = ids

    def pnum(mo):
        n = mo.group(0)
        tid = "p" + _slug(n)
        if tid in paras:
            seen["para"].append(n)
            return f'<a href="#{tid}">{n}</a>'
        if n in sect_ids:
            seen["para"].append(n)
            return f'<a href="#s{_slug(n)}">{n}</a>'
        return n

    def plist(mo):
        return mo.group(1) + re.sub(r"\d+(?:\.\d+)+", pnum, mo.group(2))

    def doc(mo):
        r = mo.group(1)
        if r in refs:
            seen["doc"].add(r)
            tip = html.escape(refs[r][:140] + ("..." if len(refs[r]) > 140 else ""), quote=True)
            return f'<a class="dref" href="#doc-{r}" title="{tip}">{r}</a>'
        return r

    out = []
    in_a = in_h = 0
    skip_next = False
    for t in _tokens(b):
        if t.startswith("<"):
            if re.match(r"<a[\s>]", t):
                in_a += 1
            elif t == "</a>":
                in_a -= 1
            elif re.match(r"<h[1-6][\s>]", t):
                in_h += 1
            elif re.match(r"</h[1-6]>", t):
                in_h -= 1
            skip_next = t.startswith('<td id="doc-')
            out.append(t)
            continue
        if in_a or in_h or skip_next:
            out.append(t)
            skip_next = False
            continue
        t = re.sub(r"(\bparagraphs?\s+)(\d+(?:\.\d+)+(?:(?:,\s*|\s+and\s+|\s+to\s+|\s+or\s+)\d+(?:\.\d+)+)*)", plist, t)
        t = re.sub(r"\b([DE]\d{1,2})\b", doc, t)
        out.append(t)
    b = "".join(out)
    report["paragraph links"] = len(seen["para"])
    report["section links"] = sorted(seen["sect"], key=int)
    report["document refs linked"] = sorted(seen["doc"])

    # Contents list: an item per section, with its subsections nested
    items, cur = [], None
    for lvl, hid, text in toc:
        link = f'<a href="#{hid}">{html.escape(text)}</a>'
        if lvl == 2:
            cur = [link, []]
            items.append(cur)
        elif cur is not None:
            cur[1].append(link)
        else:
            items.append([link, []])
    toc_html = "<ol>" + "".join(
        "<li>" + l + ("<ol>" + "".join(f"<li>{c}</li>" for c in kids) + "</ol>" if kids else "") + "</li>"
        for l, kids in items) + "</ol>"
    return h1, toc_html, b, report


def page(h1, toc_html, article, pdf, pages, form_pdf, other_href, other_label):
    pdf_url = "filings/" + pdf.replace(" ", "%20")
    form_url = "filings/" + form_pdf.replace(" ", "%20").replace("(", "%28").replace(")", "%29")
    banner = (
        '<div class="banner">'
        "<p>This is the statement exactly as I filed it with the UK Intellectual Property Office on 21 December 2026, "
        "set out as a web page so it's easier to read and to link to. The wording hasn't been changed. "
        "Numbered paragraphs and headings can be linked to, and references like D1 and E7 link to the table of documents</p>"
        f'<p><a href="{pdf_url}">Download the PDF ({pages} pages)</a> · <a href="{form_url}">Form 17 (redacted, PDF)</a> · '
        f'<a href="filings.html">Back to the filings</a> · <a href="{other_href}">{other_label}</a></p>'
        "<p>The documents it relies on are listed on the filings page. Patent documents link to Espacenet. "
        "I haven't put the copyright papers online</p>"
        "</div>"
    )
    toc_block = f'<h2 style="font-size:1rem;margin:0 0 .25rem">Contents</h2>{toc_html}'
    return (
        f"{banner}"
        f'<details class="toc toc-m"><summary>Contents</summary>{toc_html}</details>'
        f'<div class="layout"><nav class="toc toc-d" aria-label="Contents">{toc_block}</nav>'
        f"<article>{article}</article></div>"
    )
