"""Write the website in docs/ from the pages. Called by build.py after every page has passed."""
import html
import re
from calendar import month_name

HEBREW = re.compile(r"[\u0590-\u05ff\ufb1d-\ufb4f]+(?:[\s\u0590-\u05ff\ufb1d-\ufb4f]*[\u0590-\u05ff\ufb1d-\ufb4f])?")
GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]+(?:[\s,.;·’\u0370-\u03ff\u1f00-\u1fff]*[\u0370-\u03ff\u1f00-\u1fff])?")
WALK = ["In Christ", "Receive", "Meditate", "Say", "Do", "Pray", "For His glory"]


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m[2].replace(chr(34), "%22")}">{m[1]}</a>', s)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", s)
    s = HEBREW.sub(lambda m: f'<bdi lang="he">{m[0]}</bdi>', s)
    return GREEK.sub(lambda m: f'<span lang="el">{m[0]}</span>', s)


def render(md):
    """The small part of Markdown these pages use: headings, quotes, paragraphs, lists nested once."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.split("\n")
        if m := re.match(r"(#{1,3}) (.+)", block):
            out.append(f"<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>")
            block = "\n".join(lines[1:])
            if block.strip():
                out.append(render(block))
        elif block.startswith("> "):
            out.append(f"<blockquote>{inline(' '.join(l.lstrip('> ') for l in lines))}</blockquote>")
        elif re.match(r"(-|\d+\.) ", block):
            tag, items = "ul" if block[0] == "-" else "ol", ""
            for l in lines:
                text = inline(re.sub(r"^\s*(-|\d+\.) ", "", l))
                items += f"<ul><li>{text}</li></ul>" if l.startswith("  ") else f"</li><li>{text}"
            out.append(f"<{tag}>{items.removeprefix('</li>').replace('</ul><ul>', '')}</li></{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def shell(title, body, here="", up="", attrs="", foot=""):
    nav = "".join(f'<a href="{up}{f}"{" aria-current=page" if f == here else ""}>{t}</a>'
                  for f, t in (("index.html", "Today"), ("year.html", "The year"), ("people.html", "Why country")))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#14244a">
<title>{html.escape(title)}</title>
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}site.css">
<script src="{up}site.js" defer></script>
</head>
<body{attrs}>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><a class="name" href="{up}index.html">Following Jesus</a>{nav}</header>
<main id="main">
{body}
</main>
{foot}
</body>
</html>
"""


def day_page(meta, body, prev, nxt):
    mm, dd = meta["date"].split("-")
    body, more = re.search(r"^(.*?)\n\*(Read further:.*)\*\s*$", body.strip(), re.S).groups()
    head, *parts = re.split(r"\n(?=## )", body)
    head = head.split("\n", 1)[1].strip()  # the "# date · title" line is rebuilt below
    full = "full_study" in meta
    opening = f'<p class="date" data-open>{int(dd)} {month_name[int(mm)]}</p>\n<h1 data-open>{inline(meta["title"])}</h1>\n'
    if not full:
        verse, ref, head = (head.split("\n\n", 2) + [""])[:3]
        opening += (render(verse) + render(ref)).replace("<blockquote>", "<blockquote data-open>").replace("<p>", "<p data-open>")
    else:
        verse = re.search(r"^> .+$", head, re.M)[0]
        opening += render(verse).replace("<blockquote>", "<blockquote data-open>") + f'<p data-open><em>{meta["scripture"]}, KJV</em></p>'
        head = head.replace("*Full five-layer study*", "").strip()
    bands, plain = "", render(head)
    for p in parts:
        name = p.split("\n", 1)[0][3:].strip()
        if name in WALK:
            n = WALK.index(name) + 1
            extra = f'<p class="more">{inline(more)}</p>' if n == len(WALK) else ""
            bands += f'<section class="dip d{n}"><div class="w">{render(p)}{extra}</div></section>\n'
        else:
            plain += f'\n<div class="part">{render(p)}</div>'
    foot = (f'<nav class="foot" aria-label="Other days"><div class="w"><a rel="prev" href="{prev["date"]}.html">Before: {inline(prev["title"])}</a>'
            f'<a rel="next" href="{nxt["date"]}.html">Next: {inline(nxt["title"])}</a></div></nav>')
    return shell(f'{meta["title"]} ({int(dd)} {month_name[int(mm)]})',
                 f'<div class="w open">\n{opening}\n{plain}</div>\n{bands}', up="../", attrs=f' data-day="{meta["date"]}"', foot=foot)


def write(root, days, studies):
    """days and studies map a path to (front matter, body)."""
    docs = root / "docs"
    (docs / "d").mkdir(parents=True, exist_ok=True)
    metas = [m for m, _ in days.values()]
    for i, (m, b) in enumerate(days.values()):
        (docs / "d" / f'{m["date"]}.html').write_text(day_page(m, b, metas[i - 1], metas[(i + 1) % len(metas)]), encoding="utf-8")

    months, rows, cloth = "", "", ""
    by = {m["date"]: m for m in metas}
    for mm in range(1, 13):
        mine = [m for m in metas if m["date"].startswith(f"{mm:02}")]
        cloth += "".join(f'<i data-k="{mm:02}-{d:02}"></i>' if f"{mm:02}-{d:02}" in by else '<i class="gap"></i>' for d in range(1, 32))
        if not mine:
            continue
        months += f'<li><a href="#m{mm}">{month_name[mm]}</a></li>'
        rows += f'<section id="m{mm}"><h2>{month_name[mm]}</h2><ol>' + "".join(
            f'<li data-t="{html.escape(" ".join((m["title"], m["scripture"], m["topics"], m["situations"], month_name[mm])).lower())}">'
            f'<a href="d/{m["date"]}.html">{int(m["date"][3:])} <b>{inline(m["title"])}</b>'
            f'<span>{m["scripture"]}{", full study" if "full_study" in m else ""}</span></a></li>' for m in mine) + "</ol></section>"
    words = sorted({t for m in metas for k in ("topics", "situations") for t in m[k].split(", ")}, key=str.lower)
    options = "".join(f'<option value="{html.escape(w)}">' for w in words)
    study = "".join(f'<li><a href="s/{p.stem}.html">{inline(m["title"])}</a> ({m["scripture"]})</li>' for p, (m, _) in studies.items())
    (docs / "year.html").write_text(shell("The year", f"""<div class="w open year">
<h1>The year</h1>
<label for="find">Find a day by topic, situation, verse or title</label>
<input id="find" type="search" list="words" autocomplete="off"><datalist id="words">{options}</datalist>
<p id="found" role="status"></p>
<ul class="months">{months}</ul>
{rows}
<h2 style="margin-top:2.4rem">Separate word studies</h2><ul>{study}</ul>
</div>""", "year.html"), encoding="utf-8")

    (docs / "s").mkdir(exist_ok=True)
    for p, (m, b) in studies.items():
        (docs / "s" / f"{p.stem}.html").write_text(shell(m["title"], f'<div class="w open">{render(b)}</div>', up="../"), encoding="utf-8")

    vision = (root / "framework/a-people-for-his-glory.md").read_text(encoding="utf-8")
    (docs / "people.html").write_text(shell("A people for His glory", f'<div class="w open">{render(vision)}</div>', "people.html"), encoding="utf-8")

    (docs / "index.html").write_text(shell("Following Jesus", f"""<section class="today"><div class="w">
<div id="today"><p class="date">Hearing the Son, by His Spirit</p><h1>Following Jesus</h1>
<blockquote>God… hath in these last days spoken unto us by his Son.</blockquote><p><em>Hebrews 1:1-2, KJV</em></p></div>
<a class="go" id="go" href="year.html">Open today's page</a>
</div></section>
<div class="w wide home">
<h2>A people for His glory</h2>
<p>Every page takes the same walk. See what Jesus has done. Receive it. Meditate on it. Say it. Do it. Then share it, so that we become a people who live like this together.</p>
<p>Indigo cloth is dipped many times before the colour holds. A culture is made like that too, a little each day.</p>
<a class="cloth" href="year.html" aria-label="The year. Choose any day">{cloth}</a>
<p id="count" role="status"></p>
<p><a href="people.html">Why we say country</a></p>
</div>""", "index.html"), encoding="utf-8")
    (docs / ".nojekyll").touch()
    (docs / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8"><path fill="#14244a" d="M0 0h8v8H0z"/>'
                                   '<path fill="#86a7d3" d="M1 1h2v2H1zM5 1h2v2H5zM1 5h2v2H1z"/><path fill="#f2b632" d="M5 5h2v2H5z"/></svg>\n', encoding="utf-8")
