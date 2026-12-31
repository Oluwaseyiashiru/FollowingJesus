"""A study that teaches one topic from start to finish. Every verse and word opens in a sheet (docs/study.js), and the rest waits in an appendix.

A page in studies/ is written in three parts:
    the teaching        [hagah](H1897) opens a word, "James 2:22" opens a verse, "(Appendix A)" opens that part.
                        A paragraph in ***three stars*** is the answer in one line. A step may end with *its example*
    ## Appendix         ### A. ..., ### B. ...
    ## The main verse   the five layers of the main verse, shown when it is opened
"""
import html
import json
import re
import unicodedata
from functools import lru_cache

from original import NT, OT, REF, SCRIPT, bare, kjv, parse, sound, strongs, words, written
from scripture import CACHE, fetch

MAIN = "\n## The main verse\n"
STEP = "STEPBible/STEPBible-Data/master/Translators%20Amalgamated%20OT%2BNT/{}%20-%20Translators%20Amalgamated%20{}%20-%20STEPBible.org%20{}.txt"
CODES = dict(zip([*OT, *NT], ("Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Ezk Dan Hos Jol Amo Oba Jon Mic Nam Hab Zep Hag Zec Mal "
                              "Mat Mrk Luk Jhn Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jn 2Jn 3Jn Jud Rev").split()))
SOURCES = """<p>English verses: King James Version. Greek text: SBL Greek New Testament. Hebrew text: Westminster Leningrad Codex.</p>
<p>Word-by-word English: STEPBible.org Translators Amalgamated Old and New Testaments (CC BY 4.0). Word meanings: Strong’s dictionaries (public domain), digitized by Open Scriptures (CC BY-SA).</p>"""


def said(gloss):
    """'in/ beginning' -> 'in-beginning'"""
    gloss = re.sub(r"<obj\.>", "(marks the object)", gloss).replace("<", "").replace(">", "")
    return re.sub(r"[/\s]+", "-", gloss.strip(" /")).replace("(marks-the-object)", "[object]")


def greek(c):
    """[[word, Strong's number, plain English]] of one row of the Greek table, as the SBL edition reads. Where the editions differ, its word may stand in the next column."""
    clean = lambda w: re.sub("[¶⸀⸁⸂⸃]", "", w).strip()
    number = lambda n: {"6063": "G1492", "3165": "G1473"}.get(n, "G" + n)  # as Strong's has them: "to know", and "I" with its other forms
    joined = next((x for x in c[11:] if re.fullmatch(r"G\d+", x.strip())), "") if " + " in c[3] else ""  # "no" and "longer" written as one word has a number of its own
    if "SBL" in c[5] or c[0].startswith("Mrk.1.41#04"):  # there SBL alone has "angry", against nearly every manuscript and the KJV
        return [[clean(c[1].split(" (")[0]), number(re.search(r"G0*(\d+)", joined or c[3])[1]), said(c[2])]]
    for other in c[6].split(" ¦ "):
        if m := re.match(r"(.+?) \(\w+=[^)]*\)(.*?) - (G\d.*) in: .*SBL", other):
            ws, gloss, ns = m[1].split(), m[2].split(), re.findall(r"G0*(\d+)", m[3])
            if len(ws) == len(ns) > 1:
                return [[clean(w), number(n), said(gloss[i] if len(gloss) == len(ws) else m[2] if not i else "")] for i, (w, n) in enumerate(zip(ws, ns))]
            return [[clean(m[1]), number(ns[0]), said(m[2])]]
    return []


@lru_cache(maxsize=None)
def tagged():
    """Every verse as [[word, Strong's number, plain English]], by its English chapter and verse. Built once from STEPBible's tables."""
    kept = CACHE / "tagged-4.json"  # a new name whenever the reading of the tables changes
    if not kept.exists():
        out = {}
        for part in ("Mat-Jhn", "Act-Rev"):
            for l in fetch(STEP.format("TAGNT%20" + part, "Greek%20NT", "CC-BY")).splitlines():
                c = l.split("\t")
                if (m := re.match(r"(\w{3}\.\d+\.\d+)\S*#", l)) and len(c) > 6:
                    out.setdefault(m[1], []).extend(greek(c))
        for part in ("Gen-Deu", "Jos-Est", "Job-Sng", "Isa-Mal"):
            for l in fetch(STEP.format("TAHOT%20" + part, "Hebrew%20OT", "CC%20BY")).splitlines():
                c = l.split("\t")
                if (m := re.match(r"(\w{3}\.\d+\.\d+)\S*#\d+=([LQR])", l)) and len(c) > 4:
                    n = re.search(r"\{H0*(\d+)", c[4])
                    out.setdefault(m[1], []).append([written(re.sub(r"[/\\]|׀|׃.*", "", c[1])).strip(), f"H{n[1]}" if n else "", said(c[3])])
        kept.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return json.loads(kept.read_text(encoding="utf-8"))


def meaning(n):
    e = strongs("greek" if n[0] == "G" else "hebrew").get(n)
    if e:
        return {"l": e["lemma"], "x": e.get("translit") or e.get("xlit", ""), "s": e.get("strongs_def", "").strip(" {}") or e["derivation"], "k": e.get("kjv_def", "").strip(),
                "lang": "gr" if n[0] == "G" else "he", "n": n}


def split(body):
    told, _, main = body.partition(MAIN)
    told, _, more = told.partition("\n## Appendix\n")
    return told, more, main


IRREGULAR = {"wrought": "work", "given": "give", "stood": "stand", "mine": "me", "came": "come", "become": "come", "now": "present", "thought": "think", "shew": "show", "would": "will", "filled": "full"}


def root(ref, word):
    """The Strong's number of a word of this verse. Editions may differ by an accent or a vowel point."""
    here = [(bare(w).strip("־"), n) for _, v in cells(ref) for w, n, _ in v]
    letters = lambda s: "".join(c for c in unicodedata.normalize("NFD", s) if c.isalpha()).rstrip("ν")  # some editions write the last ν of a verb, some do not
    word = bare(word).strip("־")
    return next((n for w, n in here if w == word), None) or next(n for w, n in here if letters(w) == letters(word))


def keys(meta, main):
    """[(the English words, the word in the original, its Strong's number)] for the coloured words of the main verse"""
    english = re.findall(r"\*\*(.+?)\*\*", re.search(r"Key words: (.+)", main)[1])
    return [(e, w, root(meta["scripture"], w)) for e, w in zip(english, meta["word"].split(", "), strict=True)]


def cells(ref):
    """[(verse key, its words)] for every verse of a reference"""
    book, ch, vs = parse(ref)
    greek_ends = lambda v: 13 if (book, ch, v) == ("2 Corinthians", 13, 14) else v  # Greek Bibles end this chapter at verse 13
    return [(f"{book.replace('Psalms', 'Psalm')}.{ch}.{v}", tagged()[f"{CODES[book]}.{ch}.{greek_ends(v)}"]) for v in vs]


def coloured(meta, main):
    """The main verse in English, each key word in the colour it has in the original."""
    text = html.escape(kjv(meta["scripture"]), quote=False)
    for i, (e, _, n) in enumerate(keys(meta, main), 1):
        text, hit = re.subn(rf"(?<![\w>]){re.escape(html.escape(re.sub(r' [(].*', '', e), quote=False))}(?![\w<])", lambda m: f'<b class="k k{i}"><button class="wd" data-w="{n}">{m[0]}</button></b>', text, count=1, flags=re.I)
        if not hit:
            raise ValueError(f"key word {e!r} is not in the verse")
    return text


def fits(english, n):
    """Does the King James use this English for this word? Beginnings are compared: "heareth", "hear"."""
    m, starts = meaning(n), lambda s: {IRREGULAR.get(w, w)[:3] for w in re.findall(r"[a-z]+", s.lower()) if w not in ("in", "is", "are", "was", "hath")}
    return bool(m) and (not starts(english) or bool(starts(english) & starts(m["k"])))  # a word only the oldest copies have is not in Strong's


def problems(meta, body):
    try:
        coloured(meta, split(body)[2])
        wrong = [f"{e!r} is paired with {w} {n}" for e, w, n in keys(meta, split(body)[2]) if not fits(e, n)]
        if wrong:
            return wrong
        for r in {meta["scripture"], *REF.findall(body)}:
            cells(r)
        out = [f"{n} is not a Strong's number" for n in re.findall(r"\]\(([GH]\d+)\)", body) if not meaning(n)]
        told, more, _ = split(body)
        return out + [f"there is no Appendix {a}" for a in re.findall(r"\(Appendix (\w)\)", told) if f"### {a}. " not in more]
    except (KeyError, ValueError, TypeError, StopIteration) as e:
        return [f"teaching: {e!r}"]


def marker(refs):
    """Turns the verses and words of a page into buttons, and adds each new verse to refs."""
    def mark(h):
        def ref(m):
            try:
                cells(m[0])
            except KeyError:
                return m[0]  # not in this Greek text, such as John 8:10
            if m[0] not in refs:
                refs.append(m[0])
            return f'<button class="ref" data-r="{refs.index(m[0])}">{m[0]}</button>'
        h = re.sub(r'((?:^|<\w[^>]*>|[\s(])["\']*)"(?=[^<>]*(?:<|$))', "\\1“", h)  # quotation marks in the text, never those inside a tag
        h = re.sub(r'"(?=[^<>]*(?:<|$))', "”", h)
        h = REF.sub(ref, h)
        h = re.sub(r"\((<button[^>]*>[^<]*</button>)\)", r'<span class="nb">(\1)</span>', h)
        h = re.sub(r"\[([^\]]+)\]\(([GH]\d+)\)", r'<button class="wd" data-w="\2">\1</button>', h)
        return re.sub(r"\(Appendix (\w)\)", lambda m: f'<a class="ap" href="#{m[1].lower()}">Appendix {m[1]}</a>', h)
    return mark


def opens(refs, out, card=None):
    """What the sheet shows for each verse and word on the page."""
    V, W = {}, {}
    for r in refs:
        book, ch, vs = parse(r)
        for v, (key, ws) in zip(vs, cells(r)):
            V[key] = {"h": html.escape(kjv(f"{book} {ch}:{v}"), quote=False), "n": [], "o": [[w, n if n and meaning(n) else "", sound(w), g] for w, n, g in ws]}
    for n in {x[1] for v in V.values() for x in v["o"] if x[1]} | set(re.findall(r'data-w="(\w+)"', out + json.dumps(card).replace('\\"', '"'))):
        W[n] = meaning(n)
    return {"R": [{"q": r, "k": [c for c, _ in cells(r)], "w": []} for r in refs], "V": V, "N": {}, "W": dict(sorted(W.items())), "C": {"0": card} if card else {}}


SECOND = {("Mark 10:45", "for"), ("Colossians 3:23", "do"), ("James 2:13", "mercy"), ("Luke 5:38", "new"), ("Romans 2:4", "goodness"), ("John 3:14", "lifted")}  # here the word is the verse's second one, and the first is another word in Greek


def rooted(ref, ws):
    """The same, for a word given with its dictionary form: that form is matched first."""
    here = dict.fromkeys(n for _, v in cells(ref) for _, n, _ in v)
    return next((n for n in here for w in ws if meaning(n) and bare(meaning(n)["l"]) == bare(w)), None) or root(ref, ws[0])


def paired(meta, body):
    """[(Strong's number, its usual English, whether the page itself matches the two)] for the key words of a day"""
    if "Usually translated as:" not in body:  # a page of the archive: one word, and its English in the header when the verse as quoted has it
        return [(root(meta["scripture"], meta["word"]), meta["english"], True)] if "english" in meta else []
    if "full_study" not in meta:
        return [(root(meta["scripture"], w), line, False) for w, line in zip(meta["word"].split(", "), re.findall(r"Usually translated as:\*\* (.+)", body))]
    out = []
    for head, line in re.findall(r"^- \*\*.+?\*\*(.*)\n  - \*\*Usually translated as:\*\* (.+)", body, re.M):  # each line names its root, so it is matched by that
        out.append((rooted(meta["scripture"], SCRIPT.findall(head)), line, "(" not in line))  # "(KJV)" marks a word the Greek copies differ on
    return out


def tappable(told, refs):
    """Any part of a page with its verses as buttons. A button cannot stand inside a link or a summary, and headings and code stay plain."""
    kept = r"<(summary|a|h[1-6]|pre|code|button)\b.*?</\1>"
    held = [m[0] for m in re.finditer(kept, told, re.S)]
    return re.sub("\0", lambda _: held.pop(0), marker(refs)(re.sub(kept, "\0", told, flags=re.S)))


def layered(told):
    """A service note teaches a verse in five layers. The English stands with its key words in colour, the original waits closed, and the change stays open."""
    def verse(m):
        ref, english, deep = m.groups()
        for i, (head, gloss) in enumerate(re.findall(r"<li><strong>[^<]*</strong> \((.*?)\), “(.*?)”", deep), 1):
            n = rooted(ref, SCRIPT.findall(re.sub(r"<[^>]*>", "", head)))
            english = re.sub(rf"<strong>({re.escape(gloss)}[,.;:]?)</strong>", lambda w: f'<b class="k k{i}"><button class="wd" data-w="{n}">{w[1]}</button></b>', english, count=1, flags=re.I)
        deep = re.sub(r"<p><strong>\d\. (.*?)</strong></p>", r"<h3>\1</h3>", deep)
        return f"<h3>{ref}</h3>\n{english}<details><summary>The verse in {'Hebrew' if parse(ref)[0] in OT else 'Greek'}, and what its words mean</summary>{deep}</details>\n<p><strong>What changes when you see it</strong></p>"
    return re.sub(r"<h3>([^<]*)</h3>\s*<p><strong>1\. In English</strong></p>\s*(.*?)(<p><strong>2\. .*?)<p><strong>5\. What changes when you see it</strong></p>", verse, told, flags=re.S)


def closed(told):
    """The same for a finished message, which numbers its layers under headings."""
    return re.sub(r"(<h3>2\. Original Text</h3>.*?)(?=<h3>5\. )", r"<details><summary>The verse in the original, and what its words mean</summary>\1</details>\n", told, flags=re.S)


def day(meta, body, told, refs):
    """A devotional in the same form: its verses and words open in the sheet, and the original text and the further scriptures wait closed. told is the page as it was."""
    title, top, rest = re.match(r"(.*?<blockquote[^>]*>)(.*?)(</blockquote>.*)", told, re.S).groups()
    for i, (n, line, sure) in enumerate(paired(meta, body), 1):
        for e in re.findall(r"[A-Za-z' ]+", re.sub(r"\(.*?\)", "", line) + ("," + line.removeprefix("is ") if sure else "")):  # "is Christ risen" parts the two words; the first of its usual meanings that this verse has
            before = rf"^.*?(?<!\w){e.strip()}(?!\w)" if (meta["scripture"], e.strip()) in SECOND else ""
            skip = re.match(before, top, re.I | re.S).end() if before else 0
            start, top = top[:skip], top[skip:]
            top, hit = re.subn(rf"(?<!\w)(?<!\d\">){re.escape(e.strip())}(?!\w)(?=[^<>]*(?:<|$))", lambda m: f'<b class="k k{i}"><button class="wd" data-w="{n}">{m[0]}</button></b>', top, count=1, flags=re.I) if e.strip() and (sure or fits(e, n)) else (top, 0)
            top = start + top
            if hit:
                break
    lang = "Hebrew" if parse(meta["scripture"])[0] in OT else "Greek"
    five = re.compile(r'<h3>1\. .*?(<h3>2\. .*?)<h3>5\. (.*?)</h3>\s*(.*?)(<div class="part"><h2>The word</h2>.*?</div>)', re.S)
    if "full_study" in meta:  # five layers: the fifth is the point, so it leads, and the first is already the opening verse
        rest, hit = five.subn(lambda m: f'<div class="part"><h2>{m[2]}</h2>\n{m[3]}</div>\n{m[4]}\n<details><summary>The verse in {lang}, and what its words mean</summary>{re.sub(r"<h3>[0-9][.] ", "<h3>", m[1])}</details>', rest)
    elif "What changes when you see it" not in body:
        rest, hit = re.subn(r'<div class="part"><h2>The word</h2>(.*?)</div>', rf'<details><summary>The word in {lang}, and what it means</summary>\1</details>', rest, flags=re.S)
    else:
        rest, hit = re.subn(r'<div class="part"><h2>The word</h2>(.*?)(<p><strong>What changes when you see it\.</strong>.*?</p>)\s*</div>',
                            rf'<details><summary>The verse in {lang}, and what its words mean</summary>\1</details>\n\2', rest, flags=re.S)
    more = re.search(r'<div class="part"><h2>Across the Scriptures</h2>(.*?)</div>', rest, re.S)
    if not hit or not more and "## Across the Scriptures" in body:
        raise ValueError(f"{meta['date']}: a part of the day is missing")
    if more:
        rest = rest.replace(more[0], f"<details><summary>Across the Scriptures: {', '.join(re.findall(r'<p><strong>([^<]+?)[.]?</strong>', more[1]))}</summary>{more[1]}</details>")
    return title + top + tappable(rest, refs)


def page(meta, body, render):
    """(the page, the verses and words it opens)"""
    told, more, main = split(body)
    refs = [meta["scripture"]]
    mark = marker(refs)

    def listed(m):
        """A table of verses reads as a list on a phone."""
        rows = [re.findall(r"<td>(.*?)</td>", r) for r in re.findall(r"<tr>(<td>.*?)</tr>", m[0])]
        return '<ul class="wy">' + "".join(f'<li>{r[0]} <span>{". ".join(c.rstrip(".") for c in r[1:-1])}. {r[-1]}</span></li>' for r in rows) + "</ul>"

    verse = f'<blockquote class="vb">{coloured(meta, main)}<cite>{meta["scripture"]}</cite></blockquote>'
    top = re.sub(r"<h1>.*?</h1>", "", render(told), count=1)
    top = re.sub(r"<blockquote>.*?</blockquote>\s*<p><em>[^<]*KJV</em></p>", lambda _: verse, top, count=1, flags=re.S)
    top = re.sub(r"<p><strong><em>(.*?)</em></strong></p>", r'<p class="big">\1</p>', top).replace("<ol>", '<ol class="do">')
    top = re.sub(r" <em>((?:(?!<em>).)*?)</em></li>", r" <span>\1</span></li>", top)
    parts = [p.split("\n", 1) for p in re.split(r"^### ", more, flags=re.M)[1:]]
    drops = "".join(f'<details id="{head[0].lower()}"><summary>{head}</summary>{re.sub(r"<div class=.table.*?</div>", listed, render(p), flags=re.S)}</details>' for head, p in parts)
    last = chr(65 + len(parts))
    out = (f'<h1>{meta["title"]}</h1>\n<p>{meta["about"]}</p>\n<p class="how">Tap a verse to read it with its Hebrew or Greek. Tap an underlined word to see what it means.</p>\n'
           + mark(top) + '\n<h2 id="appendix">Appendix</h2>\n<p class="how">For anyone who wants to go deeper. Tap a line to open it.</p>\n' + mark(drops)
           + f'<details id="{last.lower()}"><summary>{last}. Sources</summary>{SOURCES}</details>')

    layer = {n: t.strip() for n, t in re.findall(r"^### (\d)\. [^\n]*\n(.*?)(?=^### |\Z)", main, re.M | re.S)}
    k = {n: i for i, (_, _, n) in enumerate(keys(meta, main), 1)}
    lang = "Hebrew" if parse(meta["scripture"])[0] in OT else "Greek"
    lit = mark(render(re.search(r"^> .+", layer["3"], re.M)[0])).replace("blockquote", "p")
    card = {"q": meta["scripture"], "l": lang, "en": [coloured(meta, main)], "f": "",
            "d": [f"<details><summary>{t}</summary>{h}</details>" for t, h in (("Word for word", lit), ("What the key words hold", mark(render(layer["4"]))), ("What changes when you see it", mark(render(layer["5"]))))]}

    def tap(w, n):
        return f'<button class="wd" data-w="{n}">{w}</button>' if n and meaning(n) else w
    shown = ""
    for _, ws in cells(meta["scripture"]):
        tint = lambda t, n: f'<b class="k k{k[n]}">{t}</b>' if n in k else t
        he = lang == "Hebrew"
        shown += (f'<p class="c-o {"he" if he else "gr"}" lang="{"he" if he else "grc"}"{" dir=rtl" if he else ""}>' + " ".join(tint(tap(w, n), n) for w, n, _ in ws)
                  + '</p><p class="c-x">' + " ".join(tint(html.escape(sound(w)), n) for w, n, _ in ws) + "</p>")
    card["o"] = [shown]
    return out, opens(refs, out, card)


if __name__ == "__main__":
    assert said("in/ beginning") == "in-beginning" and said("<of> name/ my") == "of-name-my" and said("<obj.>") == "[object]"
    # the tables must hold the same verse as the text the studies were checked against
    for r in ("James 2:22", "Psalm 51:1", "Malachi 4:2", "Joel 2:28", "John 1:14"):
        a, b = ([bare(w) for w in x] for x in ([w for _, v in cells(r) for w, _, _ in v], [w for w, _, _ in words(r)]))
        assert len(set(a) & set(b)) > .7 * len(set(b)), (r, a, b)
    assert fits("heareth", "H8085") and not fits("in Christ", "G2537") and not fits("own", "G5413") and not fits("great", "G1096")
    assert [w[0] for _, v in cells("Matthew 20:26") for w in v][6:8] == ["ὃς", "ἂν"] and "ἐνοικοῦν" in [w[0] for _, v in cells("Romans 8:11") for w in v]  # words where the editions differ
    assert "G3765" in [w[1] for _, v in cells("Galatians 4:7") for w in v]
    seen = []
    assert tappable('<h2>John 3:16</h2><p>John 3:16, <a href="#">John 3:3</a></p>', seen).count("<button") == 1 and seen == ["John 3:16"]
    print("teach.py is sound")
