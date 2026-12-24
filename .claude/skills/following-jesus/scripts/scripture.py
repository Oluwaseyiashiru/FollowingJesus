#!/usr/bin/env python3
"""Look up a verse: KJV, the Greek or Hebrew text, each word's root and its Strong's entry.

    python3 scripture.py "John 10:27"
    python3 scripture.py "Joshua 1:8" --brief     (texts only, no lexicon)

Texts are downloaded once and kept in ~/.cache/following-jesus.
"""
import json, re, sys, unicodedata, urllib.request
from functools import lru_cache
from pathlib import Path

CACHE = Path.home() / ".cache/following-jesus"
RAW = "https://raw.githubusercontent.com/"
NT = {n: f"{i}-{a}" for i, (n, a) in enumerate(
    [p.split("=") for p in "Matthew=Mt Mark=Mk Luke=Lk John=Jn Acts=Ac Romans=Ro 1 Corinthians=1Co "
     "2 Corinthians=2Co Galatians=Ga Ephesians=Eph Philippians=Php Colossians=Col 1 Thessalonians=1Th "
     "2 Thessalonians=2Th 1 Timothy=1Ti 2 Timothy=2Ti Titus=Tit Philemon=Phm Hebrews=Heb James=Jas "
     "1 Peter=1Pe 2 Peter=2Pe 1 John=1Jn 2 John=2Jn 3 John=3Jn Jude=Jud Revelation=Re"
     .replace("1 ", "1_").replace("2 ", "2_").replace("3 ", "3_").split()], 61)}
NT = {k.replace("_", " "): v for k, v in NT.items()}
OT = dict(p.split("=") for p in "Genesis=Gen Exodus=Exod Leviticus=Lev Numbers=Num Deuteronomy=Deut Joshua=Josh "
          "Judges=Judg Ruth=Ruth 1_Samuel=1Sam 2_Samuel=2Sam 1_Kings=1Kgs 2_Kings=2Kgs 1_Chronicles=1Chr "
          "2_Chronicles=2Chr Ezra=Ezra Nehemiah=Neh Esther=Esth Job=Job Psalms=Ps Proverbs=Prov "
          "Ecclesiastes=Eccl Song_of_Solomon=Song Isaiah=Isa Jeremiah=Jer Lamentations=Lam Ezekiel=Ezek "
          "Daniel=Dan Hosea=Hos Joel=Joel Amos=Amos Obadiah=Obad Jonah=Jonah Micah=Mic Nahum=Nah "
          "Habakkuk=Hab Zephaniah=Zeph Haggai=Hag Zechariah=Zech Malachi=Mal".split())
OT = {k.replace("_", " "): v for k, v in OT.items()}


@lru_cache(maxsize=None)
def fetch(path):
    f = CACHE / path.replace("/", "_")
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(RAW + path, timeout=60) as r:
            data = r.read()
        f.write_bytes(data)
    return f.read_text(encoding="utf-8")


def parse(ref):
    """'John 15:4-5' -> ('John', 15, [4, 5])"""
    m = re.fullmatch(r"\s*(.+?)\s+(\d+):(\d+)(?:[-–](\d+))?\s*", ref)
    if not m:
        raise ValueError(f"Cannot read the reference {ref!r}. Write it like 'John 10:27' or 'John 15:4-5'.")
    book = {"Psalm": "Psalms"}.get(m[1].title(), m[1].title().replace(" Of ", " of "))
    if book not in NT and book not in OT:
        raise ValueError(f"Unknown book {m[1]!r}. Use the full name, such as '1 Corinthians'.")
    return book, int(m[2]), list(range(int(m[3]), int(m[4] or m[3]) + 1))


def kjv(ref):
    book, ch, vs = parse(ref)
    d = json.loads(fetch(f"aruljohn/Bible-kjv/master/{book.replace(' ', '')}.json"))
    verses = {v["verse"]: v["text"] for v in next(c for c in d["chapters"] if c["chapter"] == str(ch))["verses"]}
    return " ".join(verses[str(v)] for v in vs)


def words(ref):
    """[(word as written, root or Strong's number, parsing)]. English verse numbers are converted to Hebrew ones."""
    book, ch, vs = parse(ref)
    if book in NT:
        if (book, ch, vs) == ("2 Corinthians", 13, [14]):
            vs = [13]  # Greek Bibles end this chapter at verse 13
        n = int(NT[book].split("-")[0]) - 60
        keys = {f"{n:02}{ch:02}{v:02}" for v in vs}
        rows = [l.split() for l in fetch(f"morphgnt/sblgnt/master/{NT[book]}-morphgnt.txt").splitlines()]
        return [(r[3], r[6], f"{r[1]} {r[2]}") for r in rows if r[0] in keys]
    xml, out = fetch(f"openscriptures/morphhb/master/wlc/{OT[book]}.xml"), []
    vmap = dict(re.findall(r'wlc="([^"]+)" kjv="([^"]+)"', fetch("openscriptures/morphhb/master/wlc/VerseMap.xml")))
    vmap = {k.split("!")[0]: h.split("!")[0] for h, k in vmap.items()}
    for v in vs:
        here = vmap.get(f"{OT[book]}.{ch}.{v}", f"{OT[book]}.{ch}.{v}")
        m = re.search(rf'<verse osisID="{re.escape(here)}">(.*?)</verse>', xml, re.S)
        if m:
            body = re.sub(r"<note.*?</note>", "", m[1], flags=re.S)
            for w in re.finditer(r"<w ([^>]*)>(.*?)</w>", body):
                a = dict(re.findall(r'(\w+)="([^"]*)"', w[1]))
                num = re.findall(r"\d+", a["lemma"])
                out.append((w[2].replace("/", ""), f"H{num[0]}" if num else "-", a.get("morph", "")))
    return out


def bare(s):
    """Letters and vowels only: no Hebrew chant marks, no punctuation or edition signs."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not 0x0591 <= ord(c) <= 0x05AF and c != "\u05BD")
    return re.sub(r"[^\w\u0300-\u036f\u05b0-\u05ea]", "", s).lower()


def lexicon(root):
    greek = not re.fullmatch(r"H\d+", root)
    lang = "greek" if greek else "hebrew"
    s = fetch(f"openscriptures/strongs/master/{lang}/strongs-{lang}-dictionary.js")
    d = json.loads(s[s.index('{"'):s.rindex("}") + 1])
    if not greek:
        return root, d.get(root)
    want = bare(root)
    return next(((k, v) for k, v in d.items() if bare(v.get("lemma", "")) == want), (None, None))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--brief"]
    if not args:
        sys.exit(__doc__)
    ref = " ".join(args)
    try:
        ws = words(ref)
        print(f"{ref}\nKJV: {kjv(ref)}\n\n{' '.join(w[0] for w in ws)}\n")
    except ValueError as e:
        sys.exit(str(e))
    if parse(ref)[0] in OT:
        print("Note: English verse numbers are used. A Hebrew Bible may number this verse differently.\n")
    if "--brief" not in sys.argv:
        for w, root, morph in ws:
            num, e = lexicon(root) if root != "-" else (None, None)
            e = e or {}
            print(f"{w}  <{e.get('lemma', root)}, {num or '?'}>  {morph}\n    {e.get('strongs_def', '').strip()} | KJV: {e.get('kjv_def', '')}")
