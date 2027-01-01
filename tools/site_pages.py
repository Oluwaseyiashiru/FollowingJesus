"""Write the website in docs/ from the pages. Called by build.py after every page has passed."""
import hashlib
import html
import json
import re
from calendar import day_name, month_name
from datetime import date, timedelta
from pathlib import Path, PurePosixPath

import archive
import journey
import original
import teach
import the_path

HEBREW = re.compile(r"[\u0590-\u05ff\ufb1d-\ufb4f]+(?:[\s\u0590-\u05ff\ufb1d-\ufb4f]*[\u0590-\u05ff\ufb1d-\ufb4f])?")
GREEK = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff]+(?:[\s,.;·’\u0370-\u03ff\u1f00-\u1fff]*[\u0370-\u03ff\u1f00-\u1fff])?")
WALK = ["In Christ", "Receive", "Meditate", "Say", "Do", "Pray", "For His glory"]
GROUPS = ["PO", "JP", "PC", "PP", "PS"]  # the letters a study stands under on the School of Scriptures page, in this order. Without a group line it is PO
PAGES = {"a-people-for-his-glory.md": "people.html"}
ARCHIVED = {"building-a-country", "ministering-to-the-lord", "hebrews-4-16-grace"}  # these open only inside the Priest Archive
STUDIES = '<a href="../studies.html">School of Scriptures</a>'
SCRIPT = '<script src="../study.js" defer></script>'  # verses and words open in this sheet
SHEET = '<dialog id="sheet" class="full" aria-labelledby="sh-h"><div class="bar2"><button type="button" id="back" hidden>Back</button><button type="button" id="shut">Close</button></div><div id="told" tabindex="-1"></div></dialog>'
WHEN = ["evening", "evening", "as you lie down", "as you rise", "on the way", "through the day", "at the table"]

GROUP = "https://chat.whatsapp.com/BdHqk17eOm1FZYPqn4ug3Y"
REGISTER = "https://script.google.com/macros/s/AKfycbyDQewUfVSCPSVCe4go-7tWQYPIC6KwbyTgEPQSxtxWB5Mum6KvK2CjbMhcTyfno67h/exec"  # the address of the script in the private Sheet that keeps the registrations. Without it the page has no form

PRIVATE = Path(__file__).resolve().parent.parent / "private/archive.json"  # says what is in the archive. Each collection is a folder with an ideology.md and topic/NN-name.md
ARCHIVE = json.loads(PRIVATE.read_text(encoding="utf-8")) if PRIVATE.exists() else {"collections": {}, "groups": {}}
COLLECTIONS = ARCHIVE["collections"]


def local(m):
    """A link from one page in the repo to another becomes a link between the pages built from them."""
    p = PurePosixPath(m[2])
    if p.name in PAGES:
        return f'<a href="../{PAGES[p.name]}">{m[1]}</a>'
    if p.stem in ARCHIVED:
        return f'<a href="../archive.html#{p.stem}">{m[1]}</a>'
    return f'<a href="../s/{p.stem}.html">{m[1]}</a>'


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(((?!http)[^)\s]+\.md)\)", local, s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m[2].replace(chr(34), "%22")}">{m[1]}</a>', s)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)\*", r"<em>\1</em>", s)
    return inline_scripts(s)


def inline_scripts(s):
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
            head, _, *body = [[inline(c.strip()) for c in l.strip().strip("|").split("|")] for l in lines]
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
                  for f, t in (("today.html", "Today"), ("index.html", "Journey"), ("path.html", "Path of Jesus"), ("year.html", "Find a day"), ("studies.html", "School of Scriptures"), ("retreat.html", "Retreat"), ("people.html", "Why country")))
    sight = f'<div class="scene"><img src="{up}places/{scene:02}.webp" alt="" width="1600" height="1000"></div>\n' if scene else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#0b1018">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:image" content="https://oluwaseyiashiru.github.io/FollowingJesus/docs/cover.png?v=3">
<title>{html.escape(title)}</title>
<link rel="icon" type="image/png" href="{up}icon-192.png">
<link rel="apple-touch-icon" href="{up}icon-180.png">
<link rel="manifest" href="{up}app.webmanifest">
<link rel="stylesheet" href="{up}site.css">
<script src="{up}site.js" defer></script>{script}
</head>
<body{attrs}>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><a class="name" href="{up}index.html"><img src="{up}icon-192.png" alt="" width="192" height="192"><span>Following Jesus <small>with Oluwaseyi Ashiru</small></span></a><button type="button" class="menu" popovertarget="menu">Menu</button><nav id="menu" popover aria-label="Main"><button type="button" class="menu" popovertarget="menu" popovertargetaction="hide">Close</button>{nav}</nav></header>
{sight}<main id="main">
{body}
</main>
{foot}
</body>
</html>
"""


def four(to):
    """The teachers side by side, each under his letters. to is the page that holds them."""
    return '<ul class="four">' + "".join(f'<li><a href="{to}#{c["out"]}"><b>{c["mark"]}</b><span>{c["name"]}</span></a></li>' for c in COLLECTIONS.values()) + "</ul>"


# what He says, the verse, and what changes. The order is ours and the words are His
STEPS = (("Come and see", "John 1:39", "I stop looking on from far away."), ("Follow me, and I will make you", "Matthew 4:19", "He leads, and He does the making."),
        ("Abide in me", "John 15:4", "I stop trying to bear fruit by myself."), ("I have called you friends", "John 15:15", "He tells me what He heard from His Father."),
        ("My Father, and your Father", "John 20:17", "After the cross, I am family."), ("So send I you", "John 20:21", "I go to others as He came to me."),
        ("With me where I am", "John 17:24", "I see His glory, and I am like Him."))


def aims():
    """Why this work exists, and the road the Father has in mind. It stands on the home page."""
    steps = "".join(f"<li><q>{said}</q><span>{what}</span><small>{ref}</small></li>" for said, ref, what in STEPS)
    return f"""<section class="wide vision full" id="vision">
<h2>He increases</h2>
<div class="aims"><p><b>Our vision</b>A family of sons and daughters in whom the Father sees His Son.</p>
<p><b>Our mission</b>We walk with people from “Come and see” to “so send I you”, hearing Jesus in the Scriptures by His Spirit, until Christ is formed in us.</p></div>
<ol class="walk">{steps}</ol>
<p class="grows">What never grows is how much the Father loves you, or how much you are His child. That was given whole on the first day. What grows is how much of His Son can be seen in you (Romans 8:29).</p>
</section>"""


def retreat():
    """The monthly retreat, laid out as the home page is. retreat.js registers people for the first edition that is not over yet."""
    def field(i, label, kind, fill, more=""):
        return f'<p><label for="{i}">{label}</label><input id="{i}" name="{i}" type="{kind}" autocomplete="{fill}" maxlength="120" required{more}></p>'
    # each edition's six meetings, keyed by its last day as in retreat.js. retreat.js shows the one for the first edition that is not over yet
    programs = (("2026-12-30", "Monday 28 to Wednesday 30 December, online", "Follow me, and I will make you fishers of men.", "Matthew 4:19",
                 (("places/01", "Monday, 12 noon", "He calls", "Matthew 4:19"), ("hours/01", "Monday, 6 pm", "We hear", "John 10:27"),
                  ("hours/08", "Tuesday, 12 noon", "We stay", "John 15:4"), ("hours/10", "Tuesday, 6 pm", "We lay it down", "Luke 9:23"),
                  ("hours/11", "Wednesday, 12 noon", "We walk", "Galatians 5:25"), ("hours/12", "Wednesday, 6 pm", "We are sent", "John 20:21"))),
                ("2027-01-27", "Monday 25 to Wednesday 27 January, online", "Christ also suffered for you, leaving you an example for you to follow in His steps.", "1 Peter 2:21",
                 (("places/05", "Monday, 12 noon", "He went first", "1 Peter 2:21-25"), ("hours/11", "Monday, 6 pm", "Loved before He worked", "Matthew 3:13-17"),
                  ("hours/06", "Tuesday, 12 noon", "The quiet step", "Mark 1:32-38"), ("hours/08", "Tuesday, 6 pm", "The low step", "John 13:1-17"),
                  ("hours/10", "Wednesday, 12 noon", "The step only He could take", "1 Peter 2:23-24"), ("places/07", "Wednesday, 6 pm", "He walks with us", "Luke 24:13-35"))))
    first = programs[0]
    sixes = "\n".join(f'''<section class="six wide" data-day="{day}" data-which="{html.escape(which)}" data-v="{html.escape(v)}" data-r="{r}"{"" if day == first[0] else " hidden"}><h2>Six meetings on one road</h2>
<p>Each one is a live voice chat in our WhatsApp group, with Oluwaseyi Ashiru.</p>
<ol>{"".join(f'<li><img src="{p}.webp" alt="" loading="lazy"><span>{when}</span><b>{name}</b><small>{ref}</small></li>' for p, when, name, ref in six)}</ol></section>''' for day, which, v, r, six in programs)
    return f"""<section class="say in" id="say"><p class="w" id="which">{first[1]}</p>
<h1>Three days with Jesus</h1>
<p class="v" id="verse">{first[2]}</p><p class="r" id="ref">{first[3]}</p>
<p><a class="go" href="#register">Register</a><span class="both">12 noon and 6 pm<br>Nigerian time</span></p></section>
{sixes}
<section class="ahead"><img src="places/12.webp" alt="" loading="lazy"><div class="wide"><h2>Mark your calendar</h2>
<ol><li data-day="2027-01-27"><b>January</b><span>In His Steps, 25 to 27 January 2027</span><span>Online</span></li>
<li data-day="2027-02-24"><b>February</b><span>22 to 24 February 2027</span><span>Online</span></li>
<li><b>March</b><span>A camp with fasting, in person</span><span>Place and dates soon</span></li></ol></div></section>
<section class="join wide" id="register"><div><h2>Register</h2><p id="for"></p></div>
<div><form id="reg" action="{REGISTER}" method="post"><input type="hidden" name="edition">
{field("name", "Full name", "text", "name")}{field("country", "Country", "text", "country-name")}{field("state", "State or region", "text", "address-level1")}
{field("mobile", "Mobile, with country code", "tel", "tel", r' placeholder="+234 803 000 0000" pattern="[+0-9 \(\)\-]{7,20}" title="Use numbers, for example +234 803 000 0000"')}{field("email", "Email", "email", "email")}
<p><label for="why">Why do you want to join?</label><textarea id="why" name="why" rows="3" maxlength="1000" required></textarea></p>
<p class="tick"><input id="age" name="age" value="yes" type="checkbox" required><label for="age">I am 18 or older, or my parent or guardian has agreed.</label></p>
<p class="tick"><input id="ok" name="ok" value="yes" type="checkbox" required><label for="ok">Keep my details and contact me about the retreat. Do not share them, and delete them if I ask.</label></p>
<p><button class="go">Register</button></p><p id="told" role="status"></p></form>
<div id="done" tabindex="-1" hidden><h2>You are registered</h2><p>Now join the WhatsApp group. The meetings take place there.</p><p><a class="go" href="{GROUP}">Join the WhatsApp group</a></p></div></div></section>"""


def opened(told, label=""):
    """Any page that is not a day: its title and first words stand on the picture, as they do on a day, and the rest follows."""
    h1, verse, ref, lead, rest = re.match(r"\s*(<h1>.*?</h1>)\s*(?:(<blockquote>.*?</blockquote>)\s*(<p>.*?</p>)|<p>(.*?)</p>)?(.*)", told, re.S).groups("")
    label = label and f'<p class="date">{label}</p>\n'
    lead = lead and f'<p class="lead">{lead}</p>'
    return f'<div class="dusk">\n{label}{h1}\n{verse}{ref}{lead}</div>\n<div class="w told year">{rest}</div>'


def ideology(text, days, videos, noun="videos"):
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
        told += f"<details><summary>All {len(videos):,} {noun}</summary><ul>" + "".join(
            f'<li><a href="{v["link"]}">{html.escape(v["title"])}</a> <small>{html.escape(", ".join(filter(None, (v["channel"], v["length"], v["note"]))))}</small></li>' for v in videos) + "</ul></details>"
    return told


def topic(path):
    return path.parent.name.replace("-", " ").capitalize().replace("spirit", "Spirit")


def day(meta, body, label):
    """The inside of one devotional, dated or not: the opening on the picture, the teaching, then the seven parts of the day."""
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
    return f'<div class="dusk">\n{opening}</div>\n<div class="w told">{plain}</div>\n<div class="walk"><i class="trail"></i>{bands}</div>'


def beside(prev, nxt, others="Other days", link="{}.html"):
    return (f'<nav class="foot" aria-label="{others}"><div class="w"><a rel="prev" href="{link.format(prev["date"])}">Before: {inline(prev["title"])}</a>'
            f'<a rel="next" href="{link.format(nxt["date"])}">Next: {inline(nxt["title"])}</a></div></nav>')


def day_page(meta, body, prev, nxt):
    """(the page, what its verses and words open)"""
    *year, mm, dd = meta["date"].split("-")
    label = f"{int(dd)} {month_name[int(mm)]}"
    if year:
        name = day_name[date.fromisoformat(meta["date"]).weekday()]
        label = f'{"Shabbat" if name == "Saturday" else name} {label} {year[0]}'
    told = day(meta, body, label)
    if not year:
        told = told.replace("<h1 data-open>", '<p data-open><a href="../first-year.html">From the first year</a></p>\n<h1 data-open>', 1)
    told = teach.day(meta, body, told, refs := [meta["scripture"]])
    data = teach.opens(refs, told)
    return shell(f'{meta["title"]} ({label})', told, "year.html", up="../",
                 attrs=f' class="day full study" data-day="{meta["date"]}" data-study="{meta["date"]}"',
                 foot=beside(prev, nxt) + SHEET, scene=int(mm), script=SCRIPT), data


def full_study(name, m, body):
    """A long study with every verse beside its Greek or Hebrew."""
    parts = "".join(f'<li><a href="#{at}">{head}</a></li>' for at, head in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))
    return tapped(name, m, f"""<h1>{m["title"]}</h1>
<p>{m["about"]}</p>
<p class="how">Choose a verse to read it here. Choose an underlined word to see the Hebrew, Greek or Aramaic behind it. <button type="button" id="all" aria-pressed="false">Open every layer</button></p>
<ul class="months parts">{parts}</ul>
{body}""", "full")


def tapped(name, m, told, kind="full study"):
    """A study whose verses and words open in a sheet. study.js fills it from s/<name>.json."""
    return shell(m["title"], opened(told, f'{STUDIES}, {m["scripture"]}'), "studies.html", up="../", scene=8,
                 attrs=f' class="{kind}" data-study="{name}"', script=SCRIPT, foot=SHEET)


def verses(name, refs, told):
    """What the verses and words of a page at the top of the site open."""
    (PRIVATE.parent.parent / f"docs/{name}.json").write_text(json.dumps(teach.opens(refs, told), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def find_page(title, about, metas, other):
    """The list of one year's days, with a way across to the other year."""
    months, rows = "", ""
    for mm in range(1, 13):
        mine = [m for m in metas if m["date"][-5:].startswith(f"{mm:02}")]
        if not mine:
            continue
        months += f'<li><a href="#m{mm}">{month_name[mm]}</a></li>'
        rows += f'<section id="m{mm}"><h2>{month_name[mm]}</h2><ol>' + "".join(
            f'<li data-t="{html.escape(" ".join((m["title"], m["scripture"], m["topics"], m["situations"], month_name[mm])).lower())}">'
            f'<a href="d/{m["date"]}.html">{int(m["date"][-2:])} <b>{inline(m["title"])}</b>'
            f'<span>{m["scripture"]}{", full study" if "full_study" in m else ""}</span></a></li>' for m in mine) + "</ol></section>"
    words = sorted({t for m in metas for k in ("topics", "situations") for t in m[k].split(", ")}, key=lambda w: (w.lower(), w))
    options = "".join(f'<option value="{html.escape(w)}">' for w in words)
    return shell(title, opened(f"""<h1>{title}</h1>
<p>{about}</p>
<p class="quiet">{other}</p>
<label for="find">Find a day by topic, situation, verse or title</label>
<input id="find" type="search" list="words" autocomplete="off"><datalist id="words">{options}</datalist>
<p id="found" role="status"></p>
<ul class="months">{months}</ul>
{rows}"""), "year.html", scene=1)


def write(root, year, days, studies, full, collections):
    """year (the dated one), days (the first year), studies, full studies and each collection map a path to (front matter, body)."""
    docs = root / "docs"
    (docs / "d").mkdir(parents=True, exist_ok=True)
    first, dated = ({m["date"]: m for m, _ in d.values()} for d in (days, year))
    walk = [dated.get(str(d), first[f"{d:%m-%d}"]) for d in (date(2027, 1, 1) + timedelta(n) for n in range(365))]  # a day not yet written opens the first year's page
    last = max(dated)
    assert len(dated) == (date.fromisoformat(last) - date(2027, 1, 1)).days + 1, "a day is missing: today.html counts on every day up to the last one"
    meant = {}
    for m, b in [*days.values(), *year.values()]:
        road = walk if m["date"] in dated else [*first.values()]
        i = road.index(m)
        told, data = day_page(m, b, road[i - 1], road[(i + 1) % len(road)])
        (docs / "d" / f'{m["date"]}.html').write_text(told, encoding="utf-8")
        meant |= data.pop("W")  # the days share one list of words, or the saved site would be three times the size
        (docs / "d" / f'{m["date"]}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (docs / "d/words.json").write_text(json.dumps(dict(sorted(meant.items())), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    left = "" if len(dated) == 365 else f" The days after {date.fromisoformat(last).day} {month_name[int(last[5:7])]} are still being written. Until then, each of them opens the page from the first year."
    (docs / "year.html").write_text(find_page("Find a day", f"This is the road for 2027, which is 5787 to 5788 in the Hebrew calendar.{left}", [*dated.values()], '<a class="go" href="first-year.html">Open the first year</a>'), encoding="utf-8")
    (docs / "first-year.html").write_text(find_page("The first year", "All 366 days of our first road together. They stay open to everyone.", [*first.values()], '<a class="go" href="year.html">Go to 2027</a>'), encoding="utf-8")

    (docs / "s").mkdir(exist_ok=True)
    for p, (m, b) in studies.items():
        if teach.MAIN in b:
            told, data = teach.page(m, b, render)
            (docs / "s" / f"{p.stem}.html").write_text(tapped(p.stem, m, told), encoding="utf-8")
            (docs / "s" / f"{p.stem}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            continue
        (docs / "s" / f"{p.stem}.html").write_text(shell(m["title"], opened(re.sub(r"<h1>.*?</h1>", lambda _: f'<h1>{inline(m["title"])}</h1>', render(b) + inline_scripts(original.section(m, b)), count=1), f'{STUDIES}, {m["scripture"]}'), "studies.html", up="../", scene=8), encoding="utf-8")
    groups = {k: "" for k in GROUPS}
    for p, (m, _) in studies.items():
        about = f'{m["about"]}. ' if "about" in m else ""
        groups[m.get("group", "PO")] += f'<li><a href="s/{p.stem}.html"><b>{inline(m["title"])}</b><span>{about}{m["scripture"]}</span></a></li>'
    for p, (m, b) in full.items():
        (docs / "s" / f"{p.stem}.html").write_text(tapped(p.stem, m, b) if "taught" in m else full_study(p.stem, m, b), encoding="utf-8")
        groups["PO"] += f'<li><a href="s/{p.stem}.html"><b>{m["title"]}</b><span>{m["about"]}. {m["scripture"]}</span></a></li>'
    held = {k: v for k, v in groups.items() if v}
    (docs / "studies.html").write_text(shell("School of Scriptures", opened(f"""<h1>School of Scriptures</h1>
<p>Each one teaches a single topic, from what it means to how to live it. Tap a verse or an underlined word to see the Hebrew or Greek.</p>
<ul class="letters">{"".join(f'<li><a href="#{k}">{k}</a></li>' for k in held)}</ul>
{"".join(f'<section class="lettered" id="{k}"><h2>{k}</h2><ol>{v}</ol></section>' for k, v in held.items())}
<p class="quiet"><a class="go" href="archive.html">Priest Archive</a></p>"""), "studies.html", scene=7), encoding="utf-8")

    path = {int(p.stem[:2]): p for p in sorted((root / "path").glob("*.md"))}
    (docs / "path.html").write_text(shell("The Path of Jesus", opened(f"""<h1>The Path of Jesus</h1>
<p>{len(the_path.ALL)} stops, in order, from the manger to the day when He makes all things new. Where He is, what He does, what He says, and what it means for you now.</p>
<div class="path"><div class="hold">{the_path.land()}</div><div class="stops">{the_path.the_list({n: p.stem for n, p in path.items()})}</div></div>
<details><summary>How we chose the order</summary>
<p>The Gospels do not always tell things in the same order, so some stops could stand a little earlier or later. We put the ten lepers just before Jericho, and we count two cleansings of the temple, because John tells one at the start and the others tell one at the end.</p>
<p>Some places are certain, such as Jerusalem, Nazareth and Capernaum. Others are likely, such as Cana and Sychar. Emmaus, the high mountain and the far shore are debated. The wilderness, Samaria and Decapolis are wide areas, so the light only marks the area. Bethany and the Mount of Olives are so close to Jerusalem that they share its light.</p>
<p>The last two parts tell where He is now and how He is coming back. Most of those stops have no place on the map. Christians differ about the order of the last things, so the order here is no timetable. Nobody knows the day.</p></details>"""), "path.html", scene=9), encoding="utf-8")
    for n, p in path.items():
        title, where, _, ref = the_path.ALL[n - 1]
        told = re.sub(r"<h1>.*?</h1>", f"<h1>{title}</h1>", render(p.read_text(encoding="utf-8")), count=1)
        told = re.sub("<h2>Where He (?:was|is)</h2>", lambda m: f'{m[0]}<div class="hold">{the_path.land(n, "../")}</div>', told, count=1)
        told = teach.tappable(opened(told, f'<a href="../path.html">The Path of Jesus</a>, stop {n}. {where}'), refs := [])
        (docs / "path" / f"{p.stem}.html").write_text(shell(title, told, "path.html", up="../", scene=9, attrs=f' class="full study" data-study="{p.stem}"', script=SCRIPT, foot=SHEET), encoding="utf-8")
        (docs / "path" / f"{p.stem}.json").write_text(json.dumps(teach.opens(refs, told), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    print(archive.write(root, collections))

    vision = render((root / "framework/a-people-for-his-glory.md").read_text(encoding="utf-8")).replace('href="../', 'href="')
    told = teach.tappable(opened(vision), refs := [])
    verses("people", refs, told)
    (docs / "people.html").write_text(shell("A people for His glory", told, "people.html", scene=12, attrs=' class="full study" data-study="people"', script=SCRIPT.replace("../", ""), foot=SHEET), encoding="utf-8")

    (docs / "retreat.html").write_text(shell("Retreat", retreat(), "retreat.html", attrs=' class="retreat"', scene=1, script='<script src="retreat.js" defer></script>'), encoding="utf-8")

    # today.html works out the date in the browser and opens that day's page
    (docs / "today.html").write_text(shell("Today", opened('<h1>Today</h1><p><a id="go" href="year.html">Choose a day</a></p>'), attrs=f' data-go="{last}"', scene=1), encoding="utf-8")

    refs = ["Matthew 4:19"]  # the opening verse, then the hours in their order: road.js counts on it
    refs += [r for r in re.findall(r'data-r="([^"]+)"', journey.day_list(html.escape))]
    road = teach.tappable(journey.year_road(walk), refs)
    aim = teach.tappable(aims(), refs)
    verses("journey", refs, road + aim)
    (docs / "index.html").write_text(shell("Following Jesus", f"""<section id="hero">
<canvas id="gl" role="img" aria-label="A flight over the real hills and lakes of Scripture. A company of small lights follows one Light along the road, past landmarks such as the cross and the garden, as the sky turns from sunset to night, sunrise and day."></canvas><canvas id="ov" aria-hidden="true"></canvas>
<div class="say"><div id="say"><p class="w"></p><h1>Follow me</h1><p class="v">And he saith unto them, Follow me, and I will make you fishers of men.</p><p class="r full"><button type="button" class="ref" data-r="0">Matthew 4:19</button></p></div>
<p><a class="go" id="go" href="today.html">Read today’s page</a></p></div>
<div class="bar"><div class="ctl"><button type="button" id="play" aria-pressed="false">Walk on</button><button type="button" id="prev" aria-label="Back to the last place">Back</button><button type="button" id="next" aria-label="Next place">Next</button></div>
<input id="hour" type="range" min="0" max="1439" value="0" aria-label="Hour of the day"><span id="clock"></span></div>
</section>
{aim}
<section class="places">
<div class="wide"><h2>One day with Him</h2>
<p>Our day starts in the evening, as it does in Genesis. Choose an hour to go there.</p></div>
<ol id="places">{journey.day_list(html.escape)}</ol>
<details class="wide"><summary>How we chose the hours</summary>
<p>Most of these hours come from the verse itself. John 3 only says "by night" and Luke 6 "all night", so we chose a place for them. Mark 15:33-37 gives the hours of the cross, and the sky goes dark there because Mark says it did. Some think John counts his hours from midnight, which would move the well and "Come and see". The land is drawn from measured heights, made about twice as tall so that you can see the hills. The landmarks, such as the cross and the garden, are signs and not copies of the real places. They are drawn far larger than life.</p></details>
</section>
<section class="year-road full">
<div class="wide"><h2>One year, one road</h2>
<p>365 days run from the shore where He said "Follow me" to the City He lights. Each month passes a place in Scripture. Every light is a day. Choose one to stop there. The <a href="first-year.html">first year</a> is still open too.</p>
<p id="count" role="status"></p></div>
{road}
<p class="wide end"><a class="go" href="year.html">Find a day by topic, situation or verse</a></p>
</section>
<section class="wide app" id="app">
<img src="icon-192.png" alt="The Following Jesus app icon" width="192" height="192" loading="lazy">
<h2>Keep it on your phone</h2>
<p>Install Following Jesus as an app. Every day of both years and every study then open without internet.</p>
<p><button type="button" class="go" id="install" hidden>Install the app</button></p>
<p>On an iPhone, open this page in Safari, tap Share, then Add to Home Screen. On Android, open the Chrome menu, then tap Add to Home screen or Install app.</p>
</section>""", "index.html", attrs=' data-study="journey"', foot=SHEET, script='<script src="study.js" defer></script><script src="road.js" type="module"></script>'), encoding="utf-8")
    (docs / "offline.html").write_text(shell("No internet", opened("""<h1>No internet</h1>
<p>This page is not saved on your device yet. Open it once with internet and it will be here next time.</p>
<p><a href="/FollowingJesus/docs/today.html">Open today’s page</a></p>"""), up="/FollowingJesus/docs/", scene=8), encoding="utf-8")  # shown at any address
    (docs / ".nojekyll").touch()

    # what the app saves at once. The archive is saved when it is first opened
    files = sorted(f for g in ("*.html", "*.js", "*.css", "*.webmanifest", "people.json", "journey.json", "icon*", "d/*", "s/*", "path/*", "fonts/*.woff2", "hours/*", "places/*", "scene/*")
                   for f in docs.glob(g) if f.name not in ("sw.js", "files.js"))
    mark = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:12]
    names = ["./"] + [f.relative_to(docs).as_posix() for f in files]
    (docs / "files.js").write_text(f"// {mark}\nself.FILES = {json.dumps(names)};\n", encoding="utf-8")
