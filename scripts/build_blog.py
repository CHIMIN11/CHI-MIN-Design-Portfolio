#!/usr/bin/env python3
"""CHI MIN blog generator.

Reads posts/*.md (front matter + Markdown) and writes:
  blog/index.html        — article list
  blog/<slug>.html       — one page per post
  blog/feed.xml          — RSS feed

No dependencies. Run from the repo root:  python3 scripts/build_blog.py

Supported Markdown: ## / ### headings, paragraphs, - lists, 1. lists,
> quotes, **bold**, *italic*, `code`, [links](url), ![images](url),
--- rules, and a chart block:

```bars Chart title
Label | 47
Label | 13
```
"""
import html, os, re, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
OUT = ROOT / "blog"
SITE = "https://chimin11.github.io/CHI-MIN-Design-Portfolio"
OG_IMAGE = SITE + "/assets/c8fb2eceee8d25d81a48e926c6fe17b0.jpg"
LINKEDIN_NEWSLETTER = ("https://www.linkedin.com/newsletters/"
    "%E6%96%B0%E9%AE%AE%E4%BA%BA%E6%83%B3%E9%80%B2%E4%BC%BA%E6%9C%8D%E5%99%A8%E7%A0%94%E7%99%BC"
    "%EF%BC%9F%E6%88%91%E6%8A%8A%E8%8B%B1%E6%A5%AD%E9%81%94%E6%96%B0%E8%A8%93%E7%8F%AD%E7%9A%84"
    "%E5%85%AC%E9%96%8B%E6%87%89%E5%BE%B5%E6%95%B8%E6%93%9A%E6%95%B4%E7%90%86%E7%B5%A6%E4%BD%A0-7535958242032693249/")
BEHANCE = "https://www.behance.net/CHI-MIN"

esc = lambda s: html.escape(s, quote=True)

ICONS = {
 "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
 "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3c2.2.7 3.5 2.8 3.5 5.7"/>',
 "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx=".5"/><path d="M9 2.5V6M15 2.5V6M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>',
 "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 4.5l-3 15"/>',
 "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
 "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
 "cap": '<path d="M2 9.5 12 5l10 4.5-10 4.5z"/><path d="M6 11.3V16c0 1.4 2.7 3 6 3s6-1.6 6-3v-4.7M22 9.5V15"/>',
 "book": '<path d="M4 4.5A1.5 1.5 0 0 1 5.5 3H20v15H5.5A1.5 1.5 0 0 0 4 19.5z"/><path d="M4 19.5A1.5 1.5 0 0 0 5.5 21H20v-3"/>',
 "wrench": '<path d="M14.7 6.3a4 4 0 0 0 5 5L21 10a5 5 0 0 1-6.6 6.2L7 23.5 3.5 20l7.3-7.4A5 5 0 0 1 17 6l-1.3 1.3z"/>',
 "chart": '<path d="M3 3v18h18"/><path d="M7 16v-4M11.5 16V8M16 16v-6M20.5 16V5"/>',
 "lightbulb": '<path d="M9 18h6M10 21.5h4"/><path d="M12 2.5a6.5 6.5 0 0 0-3.9 11.7c.6.5.9 1.1.9 1.8v.5h6V16c0-.7.3-1.3.9-1.8A6.5 6.5 0 0 0 12 2.5z"/>',
 "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.01"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
 "route": '<circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5"/><path d="M8.5 19H16a3.5 3.5 0 0 0 0-7H8a3.5 3.5 0 0 1 0-7h7.5"/>',
 "sparkles": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
 "pin": '<path d="M12 21.5s-7-6.3-7-12a7 7 0 0 1 14 0c0 5.7-7 12-7 12z"/><circle cx="12" cy="9.5" r="2.5"/>',
 "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
 "hash": '<path d="M5 9h15M4 15h15M10 3 8 21M16 3l-2 18"/>',
 "pen": '<path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
 "check": '<path d="m4.5 12.5 5 5 10-11"/>',
 "language": '<path d="M4 5h9M8.5 3v2M6 5c0 4 3 7 6 8M11 5c0 4-3 8-7 10"/><path d="m13 21 4-10 4 10M14.5 17.5h5"/>',
}

def icon(name, cls="ic"):
    d = ICONS.get(name)
    if not d:
        return ""
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{d}</svg>')


def icons_in(s):
    return re.sub(r":([a-z]+):", lambda m: icon(m[1]) if m[1] in ICONS else m[0], s)



# ---------------------------------------------------------------- parsing
def parse_post(path):
    raw = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta, body = {}, raw
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if m:
        for line in m.group(1).split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    meta.setdefault("title", path.stem)
    meta.setdefault("slug", re.sub(r"[^a-z0-9-]+", "-", path.stem.lower()).strip("-"))
    meta.setdefault("date", path.stem[:10])
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    if meta.get("draft", "").lower() == "true":
        return None
    meta["body"] = body
    return meta


def inline(s):
    s = esc(s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: f'<img src="{m[2]}" alt="{m[1]}" loading="lazy">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: f'<a href="{m[2]}"' + ('' if m[2].startswith(('#', '/', '.')) else ' target="_blank" rel="noopener"') + f'>{m[1]}</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return icons_in(s)


def bars(title, lines):
    rows = []
    for ln in lines:
        if "|" not in ln:
            continue
        label, val = [x.strip() for x in ln.rsplit("|", 1)]
        try:
            v = float(val.rstrip("%"))
        except ValueError:
            continue
        rows.append((label, v))
    if not rows:
        return ""
    mx = max(v for _, v in rows) or 1
    out = [f'<figure class="bars"><figcaption>{icons_in(esc(title))}</figcaption><div class="bars-grid">']
    for i, (label, v) in enumerate(rows):
        top = " top" if v == mx else ""
        num = f"{v:g}%"
        out.append(f'<div class="b-row{top}" style="--w:{v / mx * 100:.1f}%;--i:{i}">'
                   f'<span class="b-l">{esc(label)}</span><span class="b-track"><span class="b-fill"></span></span>'
                   f'<span class="b-v">{num}</span></div>')
    out.append("</div></figure>")
    return "".join(out)


def md(text):
    lines = text.split("\n")
    out, i, para = [], 0, []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            info = s[3:].strip()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i]); i += 1
            i += 1
            if info.startswith("bars"):
                out.append(bars(info[4:].strip(), block))
            else:
                out.append("<pre><code>" + esc("\n".join(block)) + "</code></pre>")
            continue
        if not s:
            flush(); i += 1; continue
        if s == "---":
            flush(); out.append("<hr>"); i += 1; continue
        h = re.match(r"^(#{2,4})\s+(.*)$", s)
        if h:
            flush()
            lvl = len(h[1])
            out.append(f"<h{lvl}>{inline(h[2])}</h{lvl}>")
            i += 1; continue
        if s.startswith(">"):
            flush()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip()); i += 1
            out.append("<blockquote><p>" + inline(" ".join(q)) + "</p></blockquote>")
            continue
        if re.match(r"^[-*]\s+", s) or re.match(r"^\d+[.)]\s+", s):
            flush()
            ordered = bool(re.match(r"^\d", s))
            tag = "ol" if ordered else "ul"
            items = []
            pat = r"^\d+[.)]\s+" if ordered else r"^[-*]\s+"
            while i < len(lines) and re.match(pat, lines[i].strip()):
                items.append(re.sub(pat, "", lines[i].strip())); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(t)}</li>" for t in items) + f"</{tag}>")
            continue
        im = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)$", s)
        if im:
            flush()
            cap = ""
            out.append(f'<figure class="pic"><img src="{esc(im[2])}" alt="{esc(im[1])}" loading="lazy">{cap}</figure>')
            i += 1; continue
        para.append(s)
        i += 1
    flush()
    return "\n".join(out)


def reading_minutes(text):
    cjk = len(re.findall(r"[㐀-鿿]", text))
    words = len(re.findall(r"[A-Za-z0-9’']+", text))
    return max(1, round(cjk / 400 + words / 220))


def date_label(p):
    if p.get("date_label"):
        return p["date_label"]
    try:
        d = datetime.date.fromisoformat(p["date"])
        return d.strftime("%Y.%m.%d")
    except ValueError:
        return p["date"]


# ---------------------------------------------------------------- templates
CSS = r"""
:root{--obs:#FFFFFF;--ink:#F7F7F9;--panel:#FFFFFF;--pink:#E0156F;--silver:#1F1F24;--gold:#A8841C;--dim:#6B6E78;--line:rgba(10,10,15,.10);--head:#0A0A0F}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--obs);color:var(--silver);font:400 17px/1.85 Inter,"Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
a{color:inherit}
.mono{font-family:"JetBrains Mono",ui-monospace,monospace;letter-spacing:.14em;text-transform:uppercase;font-size:11px}
header.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:16px;padding:16px clamp(18px,4vw,48px);background:rgba(255,255,255,.86);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.brand{font:700 18px/1 Sora,Inter,sans-serif;letter-spacing:.22em;color:var(--head);text-decoration:none;position:relative;overflow:hidden;padding:4px 0}
.brand b{color:var(--pink);font-weight:700}
.brand::after{content:"";position:absolute;inset:0;background:linear-gradient(100deg,transparent 30%,rgba(255,45,141,.35) 50%,transparent 70%);transform:translateX(-120%);animation:sweep 10s ease-in-out infinite 1.5s}
@keyframes sweep{0%,88%{transform:translateX(-120%)}100%{transform:translateX(120%)}}
nav.top a{color:var(--silver);text-decoration:none;margin-left:22px;opacity:.75;transition:opacity .25s,color .25s}
nav.top a:hover,nav.top a[aria-current]{opacity:1;color:var(--pink)}
main{max-width:1120px;margin:0 auto;padding:0 clamp(18px,4vw,48px) 96px}
.hero{padding:clamp(56px,9vw,112px) 0 40px;border-bottom:1px solid var(--line);position:relative}
.hero h1{margin:14px 0 18px;font:600 clamp(40px,7vw,84px)/1 Sora,Inter,sans-serif;letter-spacing:-.02em;color:var(--head)}
.hero h1 em{font-style:normal;color:var(--pink)}
.hero p{max-width:620px;margin:0;color:var(--dim)}
.hero .gold{color:var(--gold)}
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:28px 0 8px}
.filters button{background:none;border:1px solid var(--line);color:var(--silver);border-radius:999px;padding:9px 16px;cursor:pointer;font:500 11px/1 "JetBrains Mono",monospace;letter-spacing:.12em;transition:border-color .25s,color .25s,background .25s}
.filters button:hover{border-color:rgba(255,45,141,.6)}
.filters button[aria-pressed=true]{border-color:var(--pink);color:var(--pink);background:rgba(224,21,111,.08)}
.list{list-style:none;margin:0;padding:0}
.card{border-bottom:1px solid var(--line);transition:opacity .3s}
.card[hidden]{display:none}
.card a{display:grid;grid-template-columns:150px 1fr 40px;gap:28px;align-items:start;padding:34px 0;text-decoration:none;position:relative}
.card a::before{content:"";position:absolute;left:0;bottom:-1px;height:1px;width:0;background:var(--pink);transition:width .45s cubic-bezier(.2,.7,.2,1)}
.card a:hover::before{width:100%}
.card .meta{display:flex;flex-direction:column;gap:8px;color:var(--dim);padding-top:6px}
.card .meta .issue{color:var(--gold)}
.card .meta .ic{color:var(--dim);margin-right:6px}
.card h2{margin:0 0 10px;font:600 clamp(21px,2.4vw,28px)/1.35 Sora,Inter,"Noto Sans TC",sans-serif;color:var(--head);transition:color .25s}
.card a:hover h2{color:var(--pink)}
.card p{margin:0 0 14px;color:var(--dim);font-size:15.5px;line-height:1.75}
.tags{display:flex;flex-wrap:wrap;gap:8px}
.tag{display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:999px;padding:5px 11px;color:var(--silver);font:500 12.5px/1.2 Inter,"Noto Sans TC",sans-serif}
.tag .ic{width:12px;height:12px;color:var(--pink);margin:0}
.ic{width:1.05em;height:1.05em;vertical-align:-.17em;color:var(--pink);margin-right:.38em;flex:none}
.ic-chip{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:10px;background:rgba(224,21,111,.08);flex:none}
.ic-chip .ic{margin:0;width:20px;height:20px}
.arrow{align-self:center;justify-self:end;width:40px;height:40px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;transition:border-color .25s,transform .35s,color .25s}
.card a:hover .arrow{border-color:var(--pink);color:var(--pink);transform:translateX(4px)}
/* article */
.post-head{padding:clamp(24px,4vw,40px) 0 28px;border-bottom:1px solid var(--line);max-width:744px;margin:0 auto}
.crumb{color:var(--dim);text-decoration:none}.crumb:hover{color:var(--pink)}
.post-head .issue{display:inline-block;margin:26px 0 0;color:var(--gold);border:1px solid rgba(168,132,28,.45);border-radius:999px;padding:6px 12px}
.post-head h1{margin:18px 0 26px;font:700 clamp(28px,4vw,40px)/1.3 Inter,"Noto Sans TC",sans-serif;color:var(--head);letter-spacing:-.005em}
.author{display:flex;gap:14px;align-items:center}
.author img{width:56px;height:56px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px #fff,0 0 0 3.5px var(--pink)}
.author .who b{display:block;font-size:16px;color:var(--head);font-weight:600;line-height:1.35}
.author .who span{display:block;font-size:13.5px;color:var(--dim);line-height:1.45}
.author .who .when{display:flex;gap:14px;align-items:center;margin-top:2px}
.author .who .when .ic{color:var(--dim);margin-right:4px}
.byline{display:flex;flex-wrap:wrap;gap:8px 20px;color:var(--dim)}
.byline .dot{color:var(--pink)}
article.body{max-width:744px;margin:0 auto;padding-top:28px;font-size:18px;line-height:1.75;color:rgba(0,0,0,.88)}
article.body h2{margin:52px 0 16px;font:700 25px/1.4 Inter,"Noto Sans TC",sans-serif;color:var(--head);display:flex;gap:12px;align-items:center}
article.body h2 .ic{width:20px;height:20px;margin:0}
article.body h3{margin:36px 0 10px;font:600 19px/1.5 Inter,"Noto Sans TC",sans-serif;color:var(--head)}
article.body p{margin:0 0 22px}
article.body li .ic,article.body p > .ic:first-child{color:var(--pink)}
article.body strong{color:var(--head);font-weight:600}
article.body a{color:var(--pink);text-decoration:none;border-bottom:1px solid rgba(255,45,141,.4)}
article.body a:hover{border-color:var(--pink)}
article.body ul,article.body ol{margin:0 0 24px;padding-left:1.3em}
article.body li{margin:0 0 10px;padding-left:4px}
article.body li::marker{color:var(--pink)}
article.body ul li:has(> .ic:first-child){list-style:none;margin-left:-1.3em}
article.body ul li > .ic:first-child{margin-right:.5em}
.author .who .when{gap:4px 14px!important}
article.body blockquote{margin:30px 0;padding:18px 22px;border-left:1px solid var(--pink);background:linear-gradient(90deg,rgba(224,21,111,.06),transparent)}
article.body blockquote p{margin:0}
article.body img{max-width:100%;border-radius:6px}
.pic{margin:8px 0 30px}.pic img{display:block;width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
.pic figcaption{margin-top:10px;font-size:14px;line-height:1.5;color:var(--dim);text-align:center}
.cover{max-width:744px;margin:clamp(20px,4vw,40px) auto 0}.cover img{display:block;width:100%;height:auto;border-radius:10px}
.card .thumb{display:block;width:100%;max-height:300px;object-fit:cover;border-radius:8px;margin-bottom:18px;border:1px solid var(--line)}
article.body hr{border:0;border-top:1px solid var(--line);margin:40px 0}
article.body code{font-family:"JetBrains Mono",monospace;font-size:.88em;color:var(--gold)}
.bars{margin:8px 0 34px;padding:20px 22px 18px;border:1px solid var(--line);border-radius:8px;background:var(--ink)}
.bars figcaption{display:flex;align-items:center;font:600 14px/1 Inter,"Noto Sans TC",sans-serif;color:var(--head);margin-bottom:16px}
.bars-grid{display:grid;gap:10px}
.b-row{display:grid;grid-template-columns:96px 1fr 46px;gap:12px;align-items:center;font-size:14px;line-height:1.3}
.b-l{color:var(--silver)}
.b-track{height:8px;border-radius:999px;background:rgba(10,10,15,.07);overflow:hidden}
.b-fill{display:block;height:100%;width:0;border-radius:inherit;background:#B9BCC4;transition:width 1s cubic-bezier(.2,.7,.2,1) calc(var(--i) * 70ms)}
.b-row.top .b-fill{background:var(--pink)}
.b-row.top .b-v{color:var(--pink)}
.bars.in .b-fill{width:var(--w)}
.b-v{font:500 12.5px/1 "JetBrains Mono",monospace;text-align:right;color:var(--silver)}
.source{max-width:744px;margin:48px auto 0;padding:22px 24px;border:1px solid var(--line);border-radius:8px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between}
.source span{color:var(--dim);font-size:14px}
.btn{display:inline-flex;align-items:center;gap:10px;padding:12px 18px;border-radius:999px;border:1px solid var(--pink);color:var(--pink);text-decoration:none;font:500 11px/1 "JetBrains Mono",monospace;letter-spacing:.12em;transition:background .25s,border-color .25s}
.btn:hover{background:var(--pink);color:#fff}
.btn.ghost{border-color:var(--line);color:var(--silver)}
.pager{max-width:744px;margin:40px auto 0;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.pager a{display:block;padding:18px 20px;border:1px solid var(--line);border-radius:8px;text-decoration:none;transition:border-color .25s}
.pager a:hover{border-color:var(--pink)}
.pager .mono{color:var(--dim);display:block;margin-bottom:8px}
.pager b{font-weight:600;color:var(--head);font-size:15px;line-height:1.5;display:block}
.pager .next{text-align:right;grid-column:2}
footer{border-top:1px solid var(--line);padding:28px clamp(18px,4vw,48px);display:flex;flex-wrap:wrap;gap:12px 24px;justify-content:space-between;color:var(--dim)}
footer a{color:var(--silver);text-decoration:none;margin-left:18px}footer a:hover{color:var(--pink)}
.progress{position:fixed;left:0;top:0;height:2px;width:0;background:var(--pink);z-index:10}
@media (max-width:760px){
 body{font-size:16px}
 nav.top a{margin-left:14px}
 .card a{grid-template-columns:1fr;gap:12px;padding:26px 0}
 .card .meta{flex-direction:row;flex-wrap:wrap;gap:6px 14px;padding:0}
 .arrow{display:none}
 .b-row{grid-template-columns:76px 1fr 40px;gap:10px;font-size:13px}
 article.body{font-size:17px}
 article.body h2{font-size:21px}
 .bars{padding:16px 14px}
 .pager{grid-template-columns:1fr}.pager .next{grid-column:1}
 footer a{margin:0 14px 0 0}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.b-fill{width:var(--w)!important}}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&family=Inter:wght@400;500;600'
         '&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+TC:wght@400;500;600&display=swap" rel="stylesheet">')

JS = r"""
(function(){
 var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.25}):null;
 document.querySelectorAll('.bars').forEach(function(b){io?io.observe(b):b.classList.add('in')});
 var p=document.querySelector('.progress');
 if(p){addEventListener('scroll',function(){var h=document.documentElement;p.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+'%'},{passive:true})}
 var fb=document.querySelectorAll('.filters button');
 fb.forEach(function(btn){btn.addEventListener('click',function(){
   var t=btn.dataset.tag;fb.forEach(function(x){x.setAttribute('aria-pressed',x===btn)});
   document.querySelectorAll('.card').forEach(function(c){c.hidden=!(t==='*'||(c.dataset.tags||'').split('|').indexOf(t)>-1)});
 })});
})();
"""


def shell(title, desc, body, url, lang="zh-Hant", og_type="website", extra_head="", image=None):
    og_img = image or OG_IMAGE
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#FFFFFF">
<link rel="alternate" type="application/rss+xml" title="CHI MIN — Journal" href="{SITE}/blog/feed.xml">
{FONTS}
<style>{CSS}</style>
{extra_head}
</head>
<body>
<header class="top">
 <a class="brand" href="../index.html" aria-label="CHI MIN home">CHI MIN<b>.</b></a>
 <nav class="top mono" aria-label="Site">
  <a href="../index.html">Desk</a>
  <a href="index.html"{' aria-current="page"' if og_type == 'website' else ''}>Journal</a>
  <a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a>
 </nav>
</header>
{body}
<footer class="mono">
 <span>© {datetime.date.today().year} CHI MIN · Industrial Design · Taipei</span>
 <span><a href="feed.xml">RSS</a><a href="{LINKEDIN_NEWSLETTER}" target="_blank" rel="noopener">LinkedIn Newsletter</a><a href="../index.html">Back to Desk</a></span>
</footer>
<script>{JS}</script>
</body>
</html>
"""


def render_index(posts):
    tags = []
    for p in posts:
        for t in p["tags"]:
            if t not in tags:
                tags.append(t)
    filt = ['<button type="button" data-tag="*" aria-pressed="true">ALL</button>'] + \
           [f'<button type="button" data-tag="{esc(t)}" aria-pressed="false">{esc(t)}</button>' for t in tags]
    cards = []
    for p in posts:
        issue = f'<span class="issue">{esc(p["issue"])}</span>' if p.get("issue") else ""
        tg = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["tags"])
        cards.append(f"""<li class="card" data-tags="{esc('|'.join(p['tags']))}"><a href="{p['slug']}.html">
 <div class="meta mono"><span>{date_label(p)}</span>{issue}<span>{p['minutes']} MIN READ</span></div>
 <div lang="{p.get('lang', 'zh-Hant')}">{f'<img class="thumb" src="{esc(p["cover"])}" alt="" loading="lazy">' if p.get("cover") else ""}<h2>{esc(p['title'])}</h2><p>{esc(p.get('summary', ''))}</p><div class="tags">{tg}</div></div>
 <span class="arrow" aria-hidden="true">→</span></a></li>""")
    body = f"""<main>
<section class="hero">
 <span class="mono" style="color:var(--pink)">Journal · 設計筆記</span>
 <h1>Notes from<br>the <em>desk</em>.</h1>
 <p>在科技業做設計、行銷與展會的第一手觀察 —— AI 伺服器、CMF、工作流程，以及一路上遇到的人和事。<span class="gold">同步自 LinkedIn 電子報。</span></p>
 <div class="filters" role="group" aria-label="Filter by tag">{''.join(filt)}</div>
</section>
<ul class="list">
{''.join(cards)}
</ul>
</main>"""
    return shell("Journal — CHI MIN", "CHI MIN 的設計筆記：AI 伺服器、CMF、設計工作流程與科技業第一手觀察。",
                 body, f"{SITE}/blog/")


def render_post(p, prev, nxt):
    issue = f'<span class="issue mono">{esc(p["issue"])}</span>' if p.get("issue") else ""
    tg = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["tags"])
    src = ""
    if p.get("source"):
        label = p.get("source_label", "Original")
        src = f"""<aside class="source"><span>本文同步自 {esc(label)}。歡迎訂閱，第一時間收到新文章。</span>
 <a class="btn" href="{esc(p['source'])}" target="_blank" rel="noopener">READ ON {esc(label.upper() if label.isascii() else 'LINKEDIN')} ↗</a></aside>"""
    pager = '<nav class="pager" aria-label="More posts">'
    if nxt:
        pager += f'<a class="prev" href="{nxt["slug"]}.html"><span class="mono">← Older</span><b>{esc(nxt["title"])}</b></a>'
    if prev:
        pager += f'<a class="next" href="{prev["slug"]}.html"><span class="mono">Newer →</span><b>{esc(prev["title"])}</b></a>'
    pager += "</nav>"
    body = f"""<div class="progress" aria-hidden="true"></div>
<main>
{f'<figure class="cover"><img src="{esc(p["cover"])}" alt="" loading="eager"></figure>' if p.get("cover") else ""}
<div class="post-head" lang="{p.get('lang', 'zh-Hant')}">
 <a class="crumb mono" href="index.html">← All posts</a><br>
 {issue}
 <h1>{esc(p['title'])}</h1>
 <div class="author"><img src="avatar.jpg" alt="CHI MIN 莊琦閔" width="56" height="56">
  <div class="who"><b>Chimin 琦閔 Chuang 莊</b><span>Marketing Senior Specialist &amp; Server Industrial Designer · Inventec</span>
  <span class="when">{date_label(p)} · {p['minutes']} min read</span></div></div>
 <div class="tags" style="margin-top:20px">{tg}</div>
</div>
<article class="body" lang="{p.get('lang', 'zh-Hant')}">
{md(p['body'])}
</article>
{src}
{pager}
<div style="max-width:744px;margin:28px auto 0;display:flex;gap:12px;flex-wrap:wrap">
 <a class="btn ghost" href="index.html">ALL POSTS</a><a class="btn ghost" href="../index.html">BACK TO DESK</a>
</div>
</main>"""
    return shell(f"{p['title']} — CHI MIN", p.get("summary", p["title"]), body,
                 f"{SITE}/blog/{p['slug']}.html", lang=p.get("lang", "zh-Hant"), og_type="article",
                 image=(f"{SITE}/blog/{p['cover']}" if p.get("cover") and not p["cover"].startswith("http") else p.get("cover")))


def render_feed(posts):
    items = []
    for p in posts:
        try:
            d = datetime.datetime.fromisoformat(p["date"]).replace(hour=12)
            pub = d.strftime("%a, %d %b %Y %H:%M:%S +0800")
        except ValueError:
            pub = ""
        items.append(f"""<item><title>{esc(p['title'])}</title><link>{SITE}/blog/{p['slug']}.html</link>
<guid>{SITE}/blog/{p['slug']}.html</guid><pubDate>{pub}</pubDate><description>{esc(p.get('summary', ''))}</description></item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>CHI MIN — Journal</title><link>{SITE}/blog/</link>
<description>Design, marketing and AI server notes by CHI MIN.</description><language>zh-TW</language>
{''.join(items)}
</channel></rss>
"""


def main():
    posts = [p for p in (parse_post(f) for f in sorted(POSTS.glob("*.md"))) if p]
    for p in posts:
        p["minutes"] = reading_minutes(p["body"])
    posts.sort(key=lambda p: p["date"], reverse=True)
    slugs = [p["slug"] for p in posts]
    if len(set(slugs)) != len(slugs):
        sys.exit("Duplicate slug in posts/")
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.html"):
        old.unlink()
    (OUT / "index.html").write_text(render_index(posts), encoding="utf-8")
    for i, p in enumerate(posts):
        prev = posts[i - 1] if i > 0 else None
        nxt = posts[i + 1] if i + 1 < len(posts) else None
        (OUT / f"{p['slug']}.html").write_text(render_post(p, prev, nxt), encoding="utf-8")
    (OUT / "feed.xml").write_text(render_feed(posts), encoding="utf-8")
    print(f"Built {len(posts)} posts → blog/")


if __name__ == "__main__":
    main()
