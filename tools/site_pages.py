"""Write the website in docs/ from the pages. Called by build.py after every page has passed."""
import csv
import html
import re
from calendar import month_name
from pathlib import PurePosixPath

import journey

HEBREW = re.compile(r"[\u0590-\u05ff\ufb1d-\ufb4f]+(?:[\s\u0590-\u05ff\ufb1d-\ufb4f]*[\u0590-\u05ff\ufb1d-\ufb4f])?")
GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]+(?:[\s,.;·’\u0370-\u03ff\u1f00-\u1fff]*[\u0370-\u03ff\u1f00-\u1fff])?")
WALK = ["In Christ", "Receive", "Meditate", "Say", "Do", "Pray", "For His glory"]
PAGES = {"a-people-for-his-glory.md": "people.html", "building-a-country.md": "s/building-a-country.html"}
STUDIES = '<a href="../studies.html">Studies</a>'
WHEN = ["evening", "evening", "as you lie down", "as you rise", "on the way", "through the day", "at the table"]

COLLECTIONS = {  # folder in the repo: the folder in docs/, and what its pages say. Each folder has an ideology.md and topic/NN-name.md
    "joseph-prince": dict(out="jp", name="Joseph Prince", scene=5, about="The one idea behind everything, and thirteen beliefs in his own words"),
    "pastor-chris": dict(out="pc", name="Pastor Chris", scene=4, about="The one idea behind everything, his core ideas in his own words, and how he applies them", videos="sources/pastor-chris-messages.csv"),
}


def local(m):
    """A link from one page in the repo to another becomes a link between the pages built from them."""
    p = PurePosixPath(m[2])
    if p.name in PAGES:
        return f'<a href="../{PAGES[p.name]}">{m[1]}</a>'
    return f'<a href="../s/{p.stem}.html">{m[1]}</a>'


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(((?!http)[^)\s]+\.md)\)", local, s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m[2].replace(chr(34), "%22")}">{m[1]}</a>', s)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", s)
    s = HEBREW.sub(lambda m: f'<bdi lang="he">{m[0]}</bdi>', s)
    return GREEK.sub(lambda m: f'<span lang="el">{m[0]}</span>', s)


def render(md):
    """The small part of Markdown these pages use: headings, quotes, paragraphs, tables, lists nested once."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        lines = block.split("\n")
        if m := re.match(r"(#{1,4}) (.+)", block):
            out.append(f"<h{len(m[1])}>{inline(m[2])}</h{len(m[1])}>")
            block = "\n".join(lines[1:])
            if block.strip():
                out.append(render(block))
        elif block.startswith("> "):
            out.append(f"<blockquote>{inline(' '.join(l.lstrip('> ') for l in lines))}</blockquote>")
        elif block.startswith("|"):
            head, _, *body = [[inline(c.strip()) for c in l.strip("| ").split(" | ")] for l in lines]
            cells = lambda row, t: "".join(f"<{t}>{c}</{t}>" for c in row)
            out.append(f'<div class="table" tabindex="0"><table><thead><tr>{cells(head, "th")}</tr></thead><tbody>'
                       + "".join(f"<tr>{cells(r, 'td')}</tr>" for r in body) + "</tbody></table></div>")
        elif re.match(r"(-|\d+\.) ", block):
            tag, items = "ul" if block[0] == "-" else "ol", ""
            for l in lines:
                text = inline(re.sub(r"^\s*(-|\d+\.) ", "", l))
                items += f"<ul><li>{text}</li></ul>" if l.startswith("  ") else f"</li><li>{text}"
            out.append(f"<{tag}>{items.removeprefix('</li>').replace('</ul><ul>', '')}</li></{tag}>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def shell(title, body, here="", up="", attrs="", foot="", scene=0, script=""):
    """scene is the month whose picture stands at the top of the page."""
    mark = " aria-current=true" if up else " aria-current=page"  # a page inside a section marks the section it belongs to
    nav = "".join(f'<a href="{up}{f}"{mark if f == here else ""}>{t}</a>'
                  for f, t in (("today.html", "Today"), ("index.html", "Journey"), ("year.html", "Find a day"), ("studies.html", "Studies"), ("people.html", "Why country")))
    sight = f'<div class="scene"><img src="{up}places/{scene:02}.webp" alt="" width="1600" height="1000"></div>\n' if scene else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#0b1018">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:image" content="https://oluwaseyiashiru.github.io/FollowingJesus/docs/cover.png">
<title>{html.escape(title)}</title>
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}site.css">
<script src="{up}site.js" defer></script>{script}
</head>
<body{attrs}>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><a class="name" href="{up}index.html">Following Jesus</a><button type="button" class="menu" popovertarget="menu">Menu</button><nav id="menu" popover aria-label="Main"><button type="button" class="menu" popovertarget="menu" popovertargetaction="hide">Close</button>{nav}</nav></header>
{sight}<main id="main">
{body}
</main>
{foot}
</body>
</html>
"""


def opened(told, label=""):
    """Any page that is not a day: its title and first words stand on the picture, as they do on a day, and the rest follows."""
    h1, verse, ref, lead, rest = re.match(r"\s*(<h1>.*?</h1>)\s*(?:(<blockquote>.*?</blockquote>)\s*(<p>.*?</p>)|<p>(.*?)</p>)?(.*)", told, re.S).groups("")
    label = label and f'<p class="date">{label}</p>\n'
    lead = lead and f'<p class="lead">{lead}</p>'
    return f'<div class="dusk">\n{label}{h1}\n{verse}{ref}{lead}</div>\n<div class="w told year">{rest}</div>'


def ideology(text, days, videos):
    """The long study of one teacher: links to its parts, his devotionals under their topics, and every video listed at the end.
    days maps a topic to its list items."""
    told, parts = render(text), ""
    for head in re.findall(r"<h2>(.*?)</h2>", told):
        at = re.sub(r"\W+", "-", head.lower()).strip("-")
        parts += f'<li><a href="#{at}">{head}</a></li>'
        told = told.replace(f"<h2>{head}</h2>", f'<h2 id="{at}">{head}</h2>')
        if head in days:
            told = re.sub(rf'(<h2 id="{at}">.*?)(?=\n<h2>|\Z)', lambda m: f'{m[1]}\n<section><h3>Devotionals</h3><ol>{"".join(days[head])}</ol></section>', told, count=1, flags=re.S)
    told = told.replace("<h2 ", f'<ul class="months parts">{parts}</ul>\n<h2 ', 1)
    if videos:
        told += f"<details><summary>All {len(videos):,} videos</summary><ul>" + "".join(
            f'<li><a href="{v["link"]}">{html.escape(v["title"])}</a> <small>{html.escape(", ".join(filter(None, (v["channel"], v["length"], v["note"]))))}</small></li>' for v in videos) + "</ul></details>"
    return told


def topic(path):
    return path.parent.name.replace("-", " ").capitalize().replace("spirit", "Spirit")


def day_page(meta, body, prev, nxt, scene=0, label=""):
    """A dated page, or a page of a collection when it is given a scene and a label."""
    if not label:
        mm, dd = meta["date"].split("-")
        scene, label = int(mm), f"{int(dd)} {month_name[int(mm)]}"
        attrs, others = f' class="day" data-day="{meta["date"]}"', "Other days"
    else:
        attrs, others = ' class="day"', "Other pages"
    body, more = re.search(r"^(.*?)\n\*(Read further:.*)\*\s*$", body.strip(), re.S).groups()
    head, *parts = re.split(r"\n(?=## )", body)
    head = head.split("\n", 1)[1].strip()  # the "# date · title" line is rebuilt below
    full = "full_study" in meta
    opening = f'<p class="date" data-open>{label}</p>\n<h1 data-open>{inline(meta["title"])}</h1>\n'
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
            told = render(p).replace("</h2>", f" <small>{WHEN[n - 1]}</small></h2><div>", 1)
            bands += f'<section class="dip d{n}"><div class="w">{told}{extra}</div></div></section>\n'
        else:
            plain += f'\n<div class="part">{render(p)}</div>'
    foot = (f'<nav class="foot" aria-label="{others}"><div class="w"><a rel="prev" href="{prev["date"]}.html">Before: {inline(prev["title"])}</a>'
            f'<a rel="next" href="{nxt["date"]}.html">Next: {inline(nxt["title"])}</a></div></nav>')
    return shell(f'{meta["title"]} ({re.sub("<.*?>", "", label)})',
                 f'<div class="dusk">\n{opening}</div>\n<div class="w told">{plain}</div>\n<div class="walk"><i class="trail"></i>{bands}</div>',
                 "studies.html" if "data-day" not in attrs else "year.html", up="../", attrs=attrs, foot=foot, scene=scene)


def write(root, days, studies, collections):
    """days, studies and each collection map a path to (front matter, body)."""
    docs = root / "docs"
    (docs / "d").mkdir(parents=True, exist_ok=True)
    metas = [m for m, _ in days.values()]
    for i, (m, b) in enumerate(days.values()):
        (docs / "d" / f'{m["date"]}.html').write_text(day_page(m, b, metas[i - 1], metas[(i + 1) % len(metas)]), encoding="utf-8")

    months, rows = "", ""
    for mm in range(1, 13):
        mine = [m for m in metas if m["date"].startswith(f"{mm:02}")]
        if not mine:
            continue
        months += f'<li><a href="#m{mm}">{month_name[mm]}</a></li>'
        rows += f'<section id="m{mm}"><h2>{month_name[mm]}</h2><ol>' + "".join(
            f'<li data-t="{html.escape(" ".join((m["title"], m["scripture"], m["topics"], m["situations"], month_name[mm])).lower())}">'
            f'<a href="d/{m["date"]}.html">{int(m["date"][3:])} <b>{inline(m["title"])}</b>'
            f'<span>{m["scripture"]}{", full study" if "full_study" in m else ""}</span></a></li>' for m in mine) + "</ol></section>"
    words = sorted({t for m in metas for k in ("topics", "situations") for t in m[k].split(", ")}, key=str.lower)
    options = "".join(f'<option value="{html.escape(w)}">' for w in words)
    (docs / "year.html").write_text(shell("Find a day", opened(f"""<h1>Find a day</h1>
<label for="find">Find a day by topic, situation, verse or title</label>
<input id="find" type="search" list="words" autocomplete="off"><datalist id="words">{options}</datalist>
<p id="found" role="status"></p>
<ul class="months">{months}</ul>
{rows}"""), "year.html", scene=1), encoding="utf-8")

    (docs / "s").mkdir(exist_ok=True)
    for p, (m, b) in studies.items():
        (docs / "s" / f"{p.stem}.html").write_text(shell(m["title"], opened(re.sub(r"<h1>.*?</h1>", lambda _: f'<h1>{inline(m["title"])}</h1>', render(b), count=1), f'{STUDIES}, {m["scripture"]}'), "studies.html", up="../", scene=8), encoding="utf-8")
    country = (root / "framework/building-a-country.md").read_text(encoding="utf-8")
    (docs / "s/building-a-country.html").write_text(shell("Building a country", opened(render(country), STUDIES), "studies.html", up="../", scene=11), encoding="utf-8")
    study = "".join(f'<li><a href="s/{p.stem}.html"><b>{inline(m["title"])}</b><span>{m["scripture"]}</span></a></li>' for p, (m, _) in studies.items())
    listed = "".join(f'<li><a href="{COLLECTIONS[f]["out"]}/index.html"><b>{COLLECTIONS[f]["name"]}</b><span>His ideology in his own words, and {len(p)} devotionals by topic</span></a></li>' for f, p in collections.items())
    (docs / "studies.html").write_text(shell("Studies", opened(f"""<h1>Studies</h1>
<p>Each one takes the passage through five layers, from the English to the Greek or Hebrew and back to daily life.</p>
<section><ol><li><a href="s/building-a-country.html"><b>Building a country</b><span>Strategy, work and leadership, with Scripture beside each</span></a></li>{study}</ol></section>
<section><h2>Collections</h2><ol>{listed}</ol></section>"""), "studies.html", scene=7), encoding="utf-8")

    for folder, pages in collections.items():
        c = COLLECTIONS[folder]
        out, name, scene = docs / c["out"], c["name"], c["scene"]
        out.mkdir(exist_ok=True)
        pages, groups = list(pages.items()), {}
        for i, (p, (m, b)) in enumerate(pages):
            back = f'<a href="index.html">{name}</a>, {topic(p)}'
            (out / f"{p.stem}.html").write_text(day_page(m, b, pages[i - 1][1][0], pages[(i + 1) % len(pages)][1][0], scene, back), encoding="utf-8")
            groups.setdefault(topic(p), []).append(f'<li><a href="{p.stem}.html"><b>{inline(m["title"])}</b><span>{m["scripture"]}</span></a></li>')
        (out / "index.html").write_text(shell(name, opened(f"""<h1>{name}</h1>
<p>What he believes, drawn from his messages, and devotionals on the topics he teaches. This is an independent study. He did not write it or endorse it.</p>
<section><ol><li><a href="ideology.html"><b>His ideology</b><span>{c["about"]}</span></a></li></ol></section>
{"".join(f"<section><h2>{t}</h2><ol>{''.join(v)}</ol></section>" for t, v in groups.items())}""", STUDIES), "studies.html", up="../", scene=scene), encoding="utf-8")
        videos = list(csv.DictReader((root / c["videos"]).read_text(encoding="utf-8").splitlines())) if "videos" in c else []
        told = ideology((root / folder / "ideology.md").read_text(encoding="utf-8"), groups, videos)
        (out / "ideology.html").write_text(shell(f"{name}: his ideology", opened(told, f'<a href="index.html">{name}</a>'), "studies.html", up="../", scene=scene), encoding="utf-8")

    vision = render((root / "framework/a-people-for-his-glory.md").read_text(encoding="utf-8")).replace('href="../', 'href="')
    (docs / "people.html").write_text(shell("A people for His glory", opened(vision), "people.html", scene=12), encoding="utf-8")

    # today.html works out the date in the browser and opens that day's page
    (docs / "today.html").write_text(shell("Today", opened('<h1>Today</h1><p><a id="go" href="year.html">Choose a day</a></p>'), attrs=' data-go', scene=1), encoding="utf-8")

    (docs / "index.html").write_text(shell("Following Jesus", f"""<section id="hero">
<canvas id="gl" role="img" aria-label="A flight over the real hills and lakes of Scripture. A company of small lights follows one Light along the road, as the sky turns from sunset to night, sunrise and day."></canvas><canvas id="ov" aria-hidden="true"></canvas>
<div class="say"><div id="say"><p class="w"></p><h1>Follow me</h1><p class="v">And he saith unto them, Follow me, and I will make you fishers of men.</p><p class="r">Matthew 4:19</p></div>
<p><a class="go" id="go" href="today.html">Read today’s page</a></p></div>
<div class="bar"><div class="ctl"><button type="button" id="play" aria-pressed="false">Walk on</button><button type="button" id="prev" aria-label="Back to the last place">Back</button><button type="button" id="next" aria-label="Next place">Next</button></div>
<input id="hour" type="range" min="0" max="1439" value="0" aria-label="Hour of the day"><span id="clock"></span></div>
</section>
<section class="places">
<div class="wide"><h2>One day with Him</h2>
<p>Our day starts in the evening, as it does in Genesis. Choose an hour to go there.</p></div>
<ol id="places">{journey.day_list(html.escape)}</ol>
<details class="wide"><summary>How we chose the hours</summary>
<p>Most of these hours come from the verse itself. John 3 only says "by night" and Luke 6 "all night", so we chose a place for them. Mark 15:33-37 gives the hours of the cross, and the sky goes dark there because Mark says it did. Some think John counts his hours from midnight, which would move the well and "Come and see". The land is drawn from measured heights, made about twice as tall so that you can see the hills.</p></details>
</section>
<section class="year-road">
<div class="wide"><h2>One year, one road</h2>
<p>366 days run from the shore where He said "Follow me" to the City He lights. Each month passes a place in Scripture. Every light is a day. Choose one to stop there.</p>
<p id="count" role="status"></p></div>
{journey.year_road(metas)}
<p class="wide end"><a class="go" href="year.html">Find a day by topic, situation or verse</a></p>
</section>""", "index.html", script='<script src="road.js" type="module"></script>'), encoding="utf-8")
    (docs / ".nojekyll").touch()
    (docs / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#0b1018" d="M0 0h32v32H0z"/><path d="M0 25q9-6 16-4t16-3v14H0z" fill="#2c4058"/>'
                                   '<circle cx="16" cy="16" r="10" fill="#f3b75c" opacity=".35"/><circle cx="16" cy="16" r="4.5" fill="#fff6e2"/></svg>\n', encoding="utf-8")
