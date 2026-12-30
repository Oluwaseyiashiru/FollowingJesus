"""The Priest Archive: the studies and frameworks in one page, encrypted so that only the code opens it.

The studies live in a private repo. Clone it into a folder named private (git ignores it).
The code is never stored in the repo. Put it in the ARCHIVE_CODE environment variable, or in a file named
.archive-code (git ignores it), then run tools/build.py. Without the code or the private folder, the locked page is left as it is.
"""
import base64, csv, gzip, hashlib, html, json, os, re
from datetime import date
from pathlib import Path

import site_pages as site
import teach

ROUNDS = 600_000


def normal(code):
    return re.sub(r"[^A-Z0-9]", "", code.upper())


def code(root):
    f = root / ".archive-code"
    c = normal(os.environ.get("ARCHIVE_CODE") or (f.read_text() if f.exists() else ""))
    if c and len(c) < 12:
        raise SystemExit("The archive code needs 12 or more letters and numbers. The page is public, so a short one can be guessed by a computer.")
    return c


def page_html(text, render):
    """Render Markdown, including the code blocks and * lists the framework files use."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    out = []
    for i, part in enumerate(re.split(r"^```\w*\n(.*?)^```\s*$", text, flags=re.M | re.S)):
        if i % 2:
            out.append(f"<pre>{html.escape(part)}</pre>")
            continue
        part = re.sub(r"^(\s*)\* ", r"\1- ", part, flags=re.M)
        part = re.sub(r"^\s*(---|\*\*\*)\s*$", "", part, flags=re.M)
        part = re.sub(r"^(?!\s*(?:- |\d+\. |\||>|$))(.+)\n(?=(?:- |\d+\. ))", r"\1\n\n", part, flags=re.M)
        if part.strip():
            out.append(re.sub(r"`([^`]+)`", r"<code>\1</code>", render(part)))
    return "\n".join(out)


def contents(root, collections):
    """{pages: every page of the archive, made with the same parts as the rest of the site: {id: title, picture, html}, opens: what its verses and words open}. "home" lists the pages."""
    private = root / "private"
    groups = site.ARCHIVE["groups"]  # heading: [[file, title or null to use its own]]. A collection's name puts the files on its page
    refs, pages, home, prefix = [], {}, "", '<a href="#home">Priest Archive</a>'
    row = lambda i, title, about="": f'<li><a href="#{i}"><b>{site.inline(title)}</b>{about and f"<span>{about}</span>"}</a></li>'

    def add(i, title, body, scene, day=False, own=""):
        """own is the short name of the collection a link points inside."""
        def fix(m):
            stem = m[2]
            return next((f'href="#{k}"' for k in (stem, f"{own}-{stem}") if k in ids), f'href="{m[1]}{stem}.html{m[3] or ""}"')
        body = re.sub(r'href="\.\./archive\.html#', 'href="#', body)
        body = re.sub(r'href="\.\./((?:\w+/)?)([\w-]+)\.html(#[^"]*)?"', fix, body)
        pages[i] = dict(title=title, scene=scene, day=day, html=body if day else teach.tappable(body, refs))

    long = lambda t: site.ideology(t, {}, [])  # with links to its parts at the top

    def files(group, back, scene):
        rows = ""
        for f, title in groups[group]:
            text = (private / f if (private / f).exists() else root / f).read_text(encoding="utf-8")
            title, _, about = (title or re.search(r"^# (.+)", text, re.M)[1]).partition(" · ")
            body = re.sub(r"<h1>.*?</h1>", lambda _: f"<h1>{site.inline(title)}</h1>", page_html(text, long if group == "The builders together" else site.render), count=1)
            add(name(f), title, site.opened(teach.closed(body) if group == "Balanced messages" else body, back), scene)
            rows += row(name(f), title, about)
        return rows

    name = lambda f: "blueprint" if Path(f).stem == "SKILL" else Path(f).stem
    ids = {"home", *(name(f) for fs in groups.values() for f, _ in fs)}
    for folder, days in collections.items():
        out = site.COLLECTIONS[folder]["out"]
        ids |= {out, f"{out}-ideology", *(f"{out}-{p.stem}" for p in days)}
    talks = {f: sorted((private / "messages" / f).glob("*.md")) for f in collections}  # one page for each message: the points, scriptures and stories

    notes = {}
    for p in sorted((private / "shabbat").glob("*.md")):
        text = p.read_text(encoding="utf-8")
        notes[f"shabbat-{p.stem}"] = text, dict(l.split(": ", 1) for l in text.split("---\n")[1].splitlines())
    if notes:
        quarters, order = {}, list(notes)
        for i, (_, m) in notes.items():
            quarters.setdefault(f"quarter-{m['quarter']}", []).append(i)
        ids |= {*quarters, *notes}
        for n, i in enumerate(order):
            text, m = notes[i]
            links = "".join(row(k, notes[k][1]["title"], f"{label}, {notes[k][1]['hebrew']}")
                            for label, near in (("The Shabbat before", order[max(n - 1, 0):n]), ("The next Shabbat", order[n + 1:n + 2])) for k in near)
            back = f'{prefix}, <a href="#quarter-{m["quarter"]}">{m["theme"]}</a>'
            add(i, m["title"], site.opened(teach.layered(page_html(text, site.render)) + f"<section><h2>Other Shabbats</h2><ol>{links}</ol></section>", back), date.fromisoformat(m["date"]).month)
        # each quarter stands under its theme, with From Shabbat To Shabbat as the line below it
        rows = ""
        for q, held in quarters.items():
            dated, topics, theme = "", {}, notes[held[0]][1]["theme"]
            for i in held:
                m = notes[i][1]
                d = date.fromisoformat(m["date"])
                when = f"{d.day} {d:%B %Y}, {m['hebrew']}"
                dated += row(i, m["title"], f"{when}. {m['scripture']}")
                for topic in m["topics"].split(", "):
                    topics.setdefault(topic, []).append(row(i, m["title"], when))
            folded = "".join(f"<details><summary style='padding:.6rem 0'>{k} ({len(v)})</summary><ol>{''.join(v)}</ol></details>" for k, v in sorted(topics.items()))
            add(q, theme, site.opened(f"""<h1>{theme}</h1>
<p>From Shabbat To Shabbat</p>
<section><h2>By date</h2><ol>{dated}</ol></section>
<section><h2>By topic</h2>{folded}</section>""", prefix), 9)
            rows += row(q, theme, f"From Shabbat To Shabbat. {len(held)} service notes, by date and by topic")
        home += f"<section><h2>Shabbat services</h2><ol>{rows}</ol></section>"

    # Jesus stands first, then Paul, both apart from the teachers
    lord = ""
    for folder, i_, who, scene, heading, told_as, intro, idea in (
            ("jesus-christ", "jc", "Jesus Christ", 12, "The Lord", "His ideology, in His own words",
             "Everything He said, from Matthew to Revelation. {} messages, under the {} matters He spoke about.",
             "The one idea behind everything, twelve great beliefs in His own words, and how He makes a disciple"),
            ("paul", "paul", "Paul, who was called Saul", 10, "The apostle", "his ideology, in the order he wrote",
             "Every verse of his thirteen letters, in the order we think he wrote them, and then his words in Acts. {} messages, under the {} matters he focused on.",
             "The one idea behind everything, his letters beside his life, twelve great beliefs, and how he builds a message")):
        if not (private / folder).exists():
            continue
        told = (private / folder / "ideology.md").read_text(encoding="utf-8")
        order = re.findall(r"^### \d+\. (.+)", told.split("## The same ideology in each matter")[1].split("\n## ")[0], re.M)
        back, matters, ids = f'{prefix}, <a href="#{i_}">{who}</a>', {k: [] for k in order}, ids | {i_, f"{i_}-ideology"}
        for p in sorted((private / folder).glob("*/*.md")):
            text = p.read_text(encoding="utf-8")
            m = dict(l.split(": ", 1) for l in text.split("---\n")[1].splitlines())
            matters[m["matter"]].append((f"{i_}-{p.parent.name}-{p.stem}", m, text))
        walk, letters = [x for held in matters.values() for x in held], {}
        if folder == "paul":  # his pages are numbered in the order he wrote, and messages.csv has a row for each in that order
            number = lambda x: int(re.search(r"-(\d+)-", x[0])[1])
            walk.sort(key=number)
            for held in matters.values():
                held.sort(key=number)
            for x, r in zip(walk, csv.DictReader((private / folder / "messages.csv").read_text(encoding="utf-8").splitlines()), strict=True):
                letters.setdefault((r["Letter"], r["When"]), []).append(x)
        for n, (i, m, text) in enumerate(walk):
            near = [dict(date=k, title=v["title"]) for k, v, _ in (walk[n - 1], walk[(n + 1) % len(walk)])]
            add(i, m["title"], site.opened(page_html(text, site.render), f"{back}, {m['matter']}") + site.beside(*near, "Other messages", "#{}"), scene)
        add(f"{i_}-ideology", f"{who}: {told_as}", site.opened(long(told), back), scene)
        fold = lambda k, v, about="": f"<details><summary style='padding:.6rem 0'>{k} ({len(v)})</summary>{about}<ol>{''.join(row(i, m['title'], m['scripture']) for i, m, _ in v)}</ol></details>"
        folds = "".join(fold(k, v) for k, v in matters.items())
        lists = f"<section><h2>His messages</h2>{folds}</section>"
        if letters:
            lists = f"""<section><h2>In the order he wrote</h2>{"".join(fold(k, v, f"<p>{when[:1].upper()}{when[1:]}.</p>") for (k, when), v in letters.items())}</section>
<section><h2>By matter</h2>{folds}</section>"""
        add(i_, who, site.opened(f"""<h1>{who}</h1>
<p>{intro.format(len(walk), len(matters))}</p>
<section><ol>{row(f"{i_}-ideology", told_as.split(",")[0].capitalize(), idea)}</ol></section>
{lists}""", prefix), scene)
        lord += f'<section><h2>{heading}</h2><ol>{row(i_, who, f"His ideology, and {len(walk)} messages under {len(matters)} matters")}</ol></section>'

    for group in ("Blueprints", "Balanced messages", *(g for g in groups if g.startswith("Retreat"))):
        home += f"<section><h2>{group}</h2><ol>{files(group, prefix, 9)}</ol></section>"
    for folder, days in collections.items():
        c = site.COLLECTIONS[folder]
        out, title, scene = c["out"], c["name"], c["scene"]
        back = f'{prefix}, <a href="#{out}">{title}</a>'
        metas, topics = [m for m, _ in days.values()], {}
        for i, (p, (m, b)) in enumerate(days.items()):
            foot = site.beside(metas[i - 1], metas[(i + 1) % len(metas)], "Other pages", f"#{out}-{{}}")
            add(f"{out}-{p.stem}", m["title"], teach.day(m, b, site.day(m, b, f"{back}, {site.topic(p)}"), refs) + foot, scene, True)
            topics.setdefault(site.topic(p), []).append(row(f"{out}-{p.stem}", m["title"], m["scripture"]))
        videos = list(csv.DictReader((private / c["videos"]).read_text(encoding="utf-8").splitlines())) if "videos" in c else []
        told = site.ideology((private / folder / "ideology.md").read_text(encoding="utf-8"), topics, videos, c.get("list", "videos"))
        add(f"{out}-ideology", f"{title}: his ideology", site.opened(told, back), scene, own=out)
        more = files(title, back, scene) if title in groups else ""
        if talks[folder]:
            rows = ""
            for p in talks[folder]:
                text = p.read_text(encoding="utf-8")
                name_, _, about = re.search(r"^# (.+)", text, re.M)[1].partition(" · ")
                body = re.sub(r"<h1>.*?</h1>", lambda _: f"<h1>{site.inline(name_)}</h1>", page_html(text, site.render), count=1)
                add(f"{out}-m-{p.stem}", name_, site.opened(body, f'{back}, <a href="#{out}-messages">His messages</a>'), scene)
                rows += row(f"{out}-m-{p.stem}", name_, about)
            add(f"{out}-messages", "His messages, one by one", site.opened(f"<h1>His messages, one by one</h1>\n<p>The point, the scripture, the story, and what to do. {len(talks[folder])} so far.</p>\n<section><ol>{rows}</ol></section>", back), scene)
            more += row(f"{out}-messages", "His messages, one by one", "Every point, with its scripture and its story")
        add(out, title, site.opened(f"""<h1>{title}</h1>
<p>What he believes, drawn from his messages, and devotionals on the topics he teaches. This is an independent study. He did not write it or endorse it.</p>
<section><ol>{row(f"{out}-ideology", "His ideology", c["about"])}{more}</ol></section>
{"".join(f"<section><h2>{t}</h2><ol>{''.join(v)}</ol></section>" for t, v in topics.items())}""", prefix), scene)
    add("home", "Priest Archive", site.opened(f"""<h1>Priest Archive</h1>
<p>The Lord first, then Paul, the builders, the blueprints and the finished messages.</p>
{lord}<section><h2>The builders</h2>{site.four("")}<ol>{files("The builders together", prefix, 7)}</ol></section>{home}"""), 9)
    clash = ids & {i for p in pages.values() for i in re.findall(r' id="([^"]+)"', p["html"])}
    if clash:
        raise SystemExit(f"These sections have the same name as an archive page: {clash}")
    opens = teach.opens(refs, "".join(p["html"] for p in pages.values()))
    for r in opens["R"]:
        r["q"] += ", KJV"  # some notes quote another translation
    return pages, opens


def key(c, salt):
    return hashlib.pbkdf2_hmac("sha256", c.encode(), salt, ROUNDS)


def unlock(c, box):
    """The first page and the list of pieces. The private repo's rebuild button checks the code with this."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = {k: base64.b64decode(v) for k, v in box.items()}
    return AESGCM(key(c, raw["salt"])).decrypt(raw["iv"], raw["data"], None)


def parts(pages, opens, size=400_000):
    """The archive in small pieces, so that a page opens without waiting for the rest: ({page id: its piece}, {Bible book, or G or H for the words: its piece}, the pieces)."""
    out, where, books = [], {}, {}
    room = size
    for i, p in pages.items():
        if room >= size:
            out.append(dict(pages={}, R={}))
            room = 0
        out[-1]["pages"][i], where[i] = p, len(out) - 1
        out[-1]["R"].update({r: opens["R"][int(r)] for r in re.findall(r'data-r="(\d+)"', p["html"])})
        room += len(p["html"])
    for name, first in (("V", lambda k: k.split(".")[0]), ("W", lambda k: k[0])):
        for k, v in opens[name].items():
            if first(k) not in books:
                books[first(k)] = len(out)
                out.append({name: {}})
            out[books[first(k)]][name][k] = v
    return where, books, out


def lock(root, c, pages, opens):
    """Writes docs/archive.json, which holds the first page and the list of pieces, and the pieces in docs/locked. A piece is named by its content, and one that has not changed is left alone."""
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    store, folder = root / "docs/archive.json", root / "docs/locked"
    folder.mkdir(exist_ok=True)
    salt, was, have = os.urandom(16), None, {}
    if store.exists():
        box = json.loads(store.read_text())
        try:
            was, old_salt = gzip.decompress(unlock(c, box)), base64.b64decode(box["salt"])
            old = AESGCM(key(c, old_salt))
            have = {gzip.decompress(old.decrypt(b[:12], b[12:], None)): f.name for f in folder.glob("*.bin") for b in [f.read_bytes()]}
            salt = old_salt
        except InvalidTag:
            was, have = None, {}
            print("Note: this is a new code. The old one will stop working.")
    safe, names = AESGCM(key(c, salt)), []
    plain = lambda data: json.dumps(data, ensure_ascii=False).encode()
    small = lambda text: gzip.compress(text, mtime=0)  # locked bytes do not shrink, so this comes first
    where, books, out = parts({i: p for i, p in pages.items() if i != "home"}, opens)
    for text in map(plain, out):
        if text not in have:
            iv = os.urandom(12)
            data = iv + safe.encrypt(iv, small(text), None)
            have[text] = hashlib.sha256(data).hexdigest()[:16] + ".bin"
            (folder / have[text]).write_bytes(data)
        names.append(have[text])
    for f in folder.glob("*.bin"):
        if f.name not in names:
            f.unlink()
    text = plain(dict(home=pages["home"], where=where, books=books, parts=names))
    if text == was:
        return False
    iv = os.urandom(12)
    store.write_text(json.dumps({k: base64.b64encode(v).decode() for k, v in (("salt", salt), ("iv", iv), ("data", safe.encrypt(iv, small(text), None)))}), encoding="utf-8")
    return True


def write(root, collections):
    docs = root / "docs"
    gate = site.opened("""<h1>Priest Archive</h1>
<p>This page is locked. Enter the code to open it.</p>
<form id="open"><label for="code">Your code</label>
<input id="code" type="text" autocomplete="off" autocapitalize="characters" spellcheck="false" required>
<p><button type="submit" class="go">Open the archive</button></p>
<p id="said" role="status"></p></form>""", '<a href="studies.html">School of Scriptures</a>')
    page = site.shell("Priest Archive", f'<div id="gate">{gate}</div>\n<div id="room" tabindex="-1" hidden></div>', "studies.html", scene=9, attrs=' class="full study"', foot=site.SHEET,
                      script='<script src="study.js" defer></script><script src="archive.js" type="module"></script>')  # a module, so that its names do not meet those of study.js
    (docs / "archive.html").write_text(page.replace("aria-current=page", "aria-current=true"), encoding="utf-8")
    if not collections:
        return "The private folder is not here, so the locked archive was left as it was."
    c = code(root)
    if not c:
        return "The archive code was not given, so the locked archive was left as it was."
    return "The archive was locked with your code." if lock(root, c, *contents(root, collections)) else "The archive has not changed."
