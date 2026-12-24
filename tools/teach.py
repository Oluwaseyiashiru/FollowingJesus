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
from functools import lru_cache

from original import NT, OT, REF, bare, kjv, parse, sound, strongs, words, written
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


@lru_cache(maxsize=None)
def tagged():
    """Every verse as [[word, Strong's number, plain English]], by its English chapter and verse. Built once from STEPBible's tables."""
    kept = CACHE / "tagged.json"
    if not kept.exists():
        out = {}
        for part in ("Mat-Jhn", "Act-Rev"):
            for l in fetch(STEP.format("TAGNT%20" + part, "Greek%20NT", "CC-BY")).splitlines():
                c = l.split("\t")
                if (m := re.match(r"(\w{3}\.\d+\.\d+)\S*#", l)) and len(c) > 5 and "SBL" in c[5]:
                    out.setdefault(m[1], []).append([re.sub("[¶⸀⸁⸂⸃]", "", c[1].split(" (")[0]).strip(), "G" + re.match(r"G0*(\d+)", c[3])[1], said(c[2])])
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


def keys(meta, main):
    """[(the English words, the word in the original, its Strong's number)] for the coloured words of the main verse"""
    english = re.findall(r"\*\*(.+?)\*\*", re.search(r"Key words: (.+)", main)[1])
    roots = {bare(w).strip("־"): n for v in cells(meta["scripture"]) for w, n, _ in v[1]}
    return [(e, w, roots[bare(w).strip("־")]) for e, w in zip(english, meta["word"].split(", "), strict=True)]


def cells(ref):
    """[(verse key, its words)] for every verse of a reference"""
    book, ch, vs = parse(ref)
    return [(f"{book.replace('Psalms', 'Psalm')}.{ch}.{v}", tagged()[f"{CODES[book]}.{ch}.{v}"]) for v in vs]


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
    return not starts(english) or bool(starts(english) & starts(m["k"]))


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
    except (KeyError, ValueError, TypeError) as e:
        return [f"teaching: {e!r}"]


def marker(refs):
    """Turns the verses and words of a page into buttons, and adds each new verse to refs."""
    def mark(h):
        def ref(m):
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


def day(meta, body, told):
    """A devotional in the same form: its verses and words open in the sheet, and the original text and the further scriptures wait closed. told is the page as it was."""
    refs = [meta["scripture"]]
    roots = {bare(w).strip("־"): n for v in cells(meta["scripture"]) for w, n, _ in v[1]}
    title, top, rest = re.match(r"(.*?<blockquote[^>]*>)(.*?)(</blockquote>.*)", told, re.S).groups()
    for i, (w, line) in enumerate(zip(meta["word"].split(", "), re.findall(r"Usually translated as:\*\* (.+)", body)), 1):
        n = roots[bare(w).strip("־")]
        for e in re.findall(r"[A-Za-z' ]+", re.sub(r"\(.*?\)", "", line)):  # the first of its usual meanings that this verse has
            top, hit = re.subn(rf"(?<!\w)(?<!\d\">){re.escape(e.strip())}(?!\w)(?=[^<>]*(?:<|$))", lambda m: f'<b class="k k{i}"><button class="wd" data-w="{n}">{m[0]}</button></b>', top, count=1, flags=re.I) if fits(e, n) and e.strip() else (top, 0)
            if hit:
                break
    lang = "Hebrew" if parse(meta["scripture"])[0] in OT else "Greek"
    rest, hit = re.subn(r'<div class="part"><h2>The word</h2>(.*?)(<p><strong>What changes when you see it\.</strong>.*?</p>)\s*</div>',
                        rf'<details><summary>The verse in {lang}, and what its words mean</summary>\1</details>\n\2', rest, flags=re.S)
    more = re.search(r'<div class="part"><h2>Across the Scriptures</h2>(.*?)</div>', rest, re.S)
    if not hit or not more:
        raise ValueError(f"{meta['date']}: a part of the day is missing")
    rest = rest.replace(more[0], f"<details><summary>Across the Scriptures: {', '.join(re.findall(r'<p><strong>([^<]+?)[.]?</strong>', more[1]))}</summary>{more[1]}</details>")
    held = re.findall(r"<summary>.*?</summary>|<a .*?</a>", rest, re.S)  # a button cannot stand inside these
    rest = re.sub(r"<summary>.*?</summary>|<a .*?</a>", "\0", rest, flags=re.S)
    rest = re.sub("\0", lambda _: held.pop(0), marker(refs)(rest))
    out = title + top + rest
    return out, opens(refs, out)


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
    print("teach.py is sound")
