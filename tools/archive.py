"""The Priest Archive: the studies and frameworks in one page, encrypted so that only the code opens it.

The code is never stored in the repo. Put it in the ARCHIVE_CODE environment variable, or in a file named
.archive-code (git ignores it), then run tools/build.py. Without the code, the locked page is left as it is.
"""
import base64, html, json, os, re
from pathlib import Path

import study_page

ROUNDS = 600_000
SKILL = ".claude/skills/balanced-message"
GROUPS = [  # heading, [(file, title or None to use its own)]
    ("Blueprints", [
        (f"{SKILL}/SKILL.md", "How a balanced message is built"),
        (f"{SKILL}/references/three-voices.md", "The three voices, and how they fit together"),
        (f"{SKILL}/references/language-framework.md", "The original-language framework"),
        ("framework/building-a-country.md", None),
        ("framework/believers-country-proposals.md", None),
        (".claude/skills/following-jesus/references/house-rules.md", None)]),
    ("Balanced messages", [
        ("framework/messages/worry-philippians-4.md", "Hand It Over (worry)"),
        ("framework/messages/healing-mark-5.md", "He Took Her by the Hand (healing)")]),
    ("Pastor Poju Oyemade", [
        ("studies/ministering-to-the-lord.md", None),
        ("studies/hebrews-4-16-grace.md", None),
        ("sources/topics.md", "Where to listen, by topic")]),
]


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


def contents(root, collections, names, render):
    own = {}
    groups = [(h, [(Path(f).stem if Path(f).stem != "SKILL" else "blueprint", t, (root / f).read_text(encoding="utf-8")) for f, t in fs]) for h, fs in GROUPS]
    for folder, pages in collections.items():
        c = names[folder]
        groups.append((c["name"], [(f"{c['out']}-ideology", "His ideology", (root / folder / "ideology.md").read_text(encoding="utf-8"))]
                       + [(f"{c['out']}-{p.stem}", m["title"], b) for p, (m, b) in pages.items()]))
        if "videos" in c:
            told = [(p.parent.name.replace("-", " ").capitalize(), m, b) for p, (m, b) in pages.items()]
            with open(root / c["videos"], encoding="utf-8", newline="") as videos:
                own[c["name"]] = study_page.page(render, c["name"], groups[-1][1][0][2], told, videos)
    ids = {i for _, items in groups for i, _, _ in items}
    def fix(m):
        up, stem, anchor = m[1], m[2], m[3] or ""
        return f'href="#{stem}"' if stem in ids else f'href="{up}{stem}.html{anchor}"'
    out = []
    for h, items in groups:
        done = []
        for i, t, text in items:
            body = page_html(text, render)
            body = re.sub(r'href="\.\./archive\.html#([^"]+)"', r'href="#\1"', body)
            body = re.sub(r'href="\.\./((?:\w+/)?)([\w-]+)\.html(#[^"]*)?"', fix, body)
            body = re.sub(r"\A\s*<h1>(.*?)</h1>", "", body, count=1)
            title = t or re.search(r"^# (.+)", text, re.M)[1]
            done.append({"id": i, "title": title, "html": body})
        if h in own:  # this study keeps its own page design
            done[0] = {"id": done[0]["id"], "title": done[0]["title"], "page": own[h]}
        out.append({"name": h, "items": done})
    return json.dumps(out, ensure_ascii=False)


def key(c, salt):
    import hashlib
    return hashlib.pbkdf2_hmac("sha256", c.encode(), salt, ROUNDS)


def unlock(c, box):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = {k: base64.b64decode(box[k]) for k in ("salt", "iv", "data")}
    return AESGCM(key(c, raw["salt"])).decrypt(raw["iv"], raw["data"], None).decode()


def lock(c, text):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    salt, iv = os.urandom(16), os.urandom(12)
    data = AESGCM(key(c, salt)).encrypt(iv, text.encode(), None)
    return {k: base64.b64encode(v).decode() for k, v in (("salt", salt), ("iv", iv), ("data", data))}


def write(root, collections, names, render, shell):
    docs, store = root / "docs", root / "docs/archive.json"
    body = """<div class="w open year" id="gate">
<h1>Priest Archive</h1>
<form id="open"><label for="code">This page is locked. Enter the code to open it.</label>
<input id="code" type="text" autocomplete="off" autocapitalize="characters" spellcheck="false" required>
<p><button type="submit" class="go">Open the archive</button></p>
<p id="told" role="status"></p></form>
</div>
<div class="w open year" id="room" tabindex="-1" hidden></div>"""
    (docs / "archive.html").write_text(shell("Priest Archive", body, scene=9, script='<script src="archive.js" defer></script>'), encoding="utf-8")
    c = code(root)
    if not c:
        return "The archive code was not given, so the locked archive was left as it was."
    text = contents(root, collections, names, render)
    if store.exists():
        from cryptography.exceptions import InvalidTag
        try:
            if unlock(c, json.loads(store.read_text())) == text:
                return "The archive has not changed."
        except InvalidTag:
            print("Note: this is a new code. The old one will stop working.")
    store.write_text(json.dumps(lock(c, text)), encoding="utf-8")
    return "The archive was locked with your code."
