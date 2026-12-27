#!/usr/bin/env python3
"""Look up a verse: KJV, the Greek, Hebrew or Aramaic text, each word's root and its Strong's entry.

    python3 scripture.py "John 10:27"
    python3 scripture.py "Joshua 1:8" --brief     (texts only, no lexicon)
    python3 scripture.py --uses H1897             (every place the Bible uses this Hebrew or Aramaic word)
    python3 scripture.py --uses G3309             (the same for a Greek word; its dictionary form works too)
    python3 scripture.py --check                  (self-check)

Texts are downloaded once and kept in ~/.cache/following-jesus.
"""
import json, re, signal, sys, unicodedata, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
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

# Aramaic words the New Testament writes in Greek letters. Strong's has no usable entry under these spellings.
ARAMAIC_IN_GREEK = {
    "ταλιθα": "little girl (Mark 5:41, which translates it)",
    "κουμ": "get up (Mark 5:41, which translates it)",
    "εφφαθα": "be opened (Mark 7:34, which translates it)",
    "αββα": "father, the father; always followed by the Greek 'ho pater' (Mark 14:36; Romans 8:15; Galatians 4:6)",
    "ελωι": "my God (Mark 15:34, which translates it)",
    "λεμα": "why, for what (Matthew 27:46; Mark 15:34)",
    "σαβαχθανι": "you have left me (Matthew 27:46; Mark 15:34); the Hebrew of Psalm 22:1 uses a different verb, azab",
    "μαρανα": "our Lord (1 Corinthians 16:22), read with 'tha'",
    "θα": "come (1 Corinthians 16:22); dividing it 'maran atha', our Lord has come, is also possible",
    "ραββουνι": "my teacher (Mark 10:51; John 20:16, which translates it)",
    "μαμωνας": "wealth, property (Matthew 6:24; Luke 16:9-13)",
    "γαββαθα": "the name of the place called the Pavement (John 19:13)",
}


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


@cache
def strongs(lang):
    s = fetch(f"openscriptures/strongs/master/{lang}/strongs-{lang}-dictionary.js")
    return json.loads(s[s.index('{"'):s.rindex("}") + 1])


@cache
def greek_index():
    """Strong's numbers by spelling, then MorphGNT's own {word: (number, short meaning)} for spellings Strong's lacks."""
    exact, modern = {}, {}
    for num, e in strongs("greek").items():
        exact.setdefault(bare(e.get("lemma", "")), []).append(num)
    for block in re.split(r"\n(?=\S)", fetch("morphgnt/morphological-lexicon/master/lexemes.yaml")):
        num, gloss = re.search(r"^ +strongs: *(\d+)", block, re.M), re.search(r"^ +gloss: *(.+)", block, re.M)
        modern[block.split(":\n")[0]] = (f"G{num[1]}" if num else None, gloss[1] if gloss else "")
    return exact, modern


@cache
def lexicon(root):
    if re.fullmatch(r"H\d+", root):
        return root, strongs("hebrew").get(root)
    plain = "".join(c for c in bare(root) if not unicodedata.combining(c))
    if plain in ARAMAIC_IN_GREEK:
        return "Aramaic", {"lemma": root, "strongs_def": ARAMAIC_IN_GREEK[plain]}
    exact, modern = greek_index()
    hits, (num, gloss) = exact.get(bare(root), []), modern.get(root, (None, ""))
    # The exact spelling wins, because MorphGNT's list has a few wrong numbers (it gives 182 for hamartia, sin).
    num = hits[0] if len(hits) == 1 or (hits and num not in hits) else num
    if num in strongs("greek"):
        e = strongs("greek")[num]
        return num, e if e.get("strongs_def") else {**e, "strongs_def": gloss}
    return None, {"lemma": root, "strongs_def": gloss}


def clean(s):
    """Text ready to paste: no Hebrew chant marks and no editors' signs."""
    return re.sub("[\u0591-\u05AF\u05BD\u2E00-\u2E05]", "", s)


def language(ref, ws):
    if parse(ref)[0] in NT:
        return "Greek"
    found = {"Aramaic" if m.startswith("A") else "Hebrew" for _, _, m in ws}
    return " and ".join(sorted(found, reverse=True))


def uses(num):
    """[(English reference, word as written)] for a Strong's number (H1897, G3309) or a Greek dictionary form."""
    out, greek = [], not re.fullmatch(r"[Hh]\d+", num)
    want = num.upper() if re.fullmatch(r"[Gg]\d+", num) else bare(num)
    if greek:
        paths = {b: f"morphgnt/sblgnt/master/{a}-morphgnt.txt" for b, a in NT.items()}
    else:
        want = num[1:]
        paths = {b: f"openscriptures/morphhb/master/wlc/{a}.xml" for b, a in OT.items()}
        vm = re.findall(r'wlc="([^"]+)" kjv="([^"]+)"', fetch("openscriptures/morphhb/master/wlc/VerseMap.xml"))
        vm = {h.split("!")[0]: k.split("!")[0] for h, k in vm}
    with ThreadPoolExecutor(8) as pool:
        texts = dict(zip(paths, pool.map(fetch, paths.values())))
    for book, text in texts.items():
        if greek:
            for r in map(str.split, text.splitlines()):
                if want in (lexicon(r[6])[0], bare(r[6])):
                    out.append((f"{book} {int(r[0][2:4])}:{int(r[0][4:])}", r[3]))
            continue
        for osis, body in re.findall(r'<verse osisID="([^"]+)">(.*?)</verse>', text, re.S):
            for attrs, w in re.findall(r"<w ([^>]*)>(.*?)</w>", re.sub(r"<note.*?</note>", "", body, flags=re.S)):
                if want in re.findall(r"\d+", re.search(r'lemma="([^"]*)"', attrs)[1]):
                    _, c, v = vm.get(osis, osis).split(".")
                    out.append((f"{book} {c}:{v}", w.replace("/", "")))
    return out


def show_uses(num, limit=12):
    found = uses(num)
    if not found:
        raise ValueError(f"No use of {num} found. For a Greek word, try the dictionary form printed between < > in a verse lookup.")
    refs = list(dict.fromkeys(r for r, _ in found))
    print(f"{num} is used {len(found)} times in {len(refs)} verses.")
    print("By book: " + ", ".join(f"{b} {n}" for b, n in Counter(r.rsplit(" ", 1)[0] for r, _ in found).items()))
    print("Forms: " + ", ".join(f"{w} {n}" for w, n in Counter(bare(w) for _, w in found).most_common(8)) + "\n")
    step = max(1, -(-len(refs) // limit))
    for r in refs[::step]:
        try:
            print(f"{r}  {kjv(r)}")
        except KeyError:
            print(f"{r}  (numbered differently in the KJV)")
    if step > 1:
        print(f"\nShown: 1 verse in {step}. All: " + "; ".join(refs[:150]) + (" ..." if len(refs) > 150 else ""))


def check():
    for ref, lang in {"Daniel 2:28": "Aramaic", "Daniel 2:4": "Hebrew and Aramaic", "Joshua 1:8": "Hebrew", "Mark 5:41": "Greek"}.items():
        assert language(ref, words(ref)) == lang, ref
    assert all(lexicon(r)[1] for _, r, _ in words("Mark 5:41")), "an Aramaic word in Mark 5:41 has no meaning"
    assert {"Luke 19:35", "1 Peter 5:7"} == {r for r, _ in uses("G1977")}
    assert len(uses("μαμωνᾶς")) == 4 and len(uses("αββα")) == 3
    assert "Daniel 2:28" in {r for r, _ in uses("H7328")}, "Aramaic number not found"
    for word, num in {"σῴζω": "G4982", "φοβέομαι": "G5399", "ἁμαρτία": "G266", "στέφανος": "G4735"}.items():
        assert lexicon(word)[0] == num, word
    assert clean("\u2E00κουμ,") == "κουμ,"
    hagah = {r for r, _ in uses("H1897")}
    assert {"Joshua 1:8", "Psalms 1:2", "Isaiah 31:4"} <= hagah
    print("ok")


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # so "| head" ends quietly
    if sys.argv[1:] == ["--check"]:
        sys.exit(check())
    if len(sys.argv) == 3 and sys.argv[1] == "--uses":
        try:
            sys.exit(show_uses(sys.argv[2]))
        except ValueError as e:
            sys.exit(str(e))
    args = [a for a in sys.argv[1:] if a != "--brief"]
    if not args:
        sys.exit(__doc__)
    ref = " ".join(args)
    try:
        ws = words(ref)
        print(f"{ref} ({language(ref, ws)})\nKJV: {kjv(ref)}\n\n{clean(' '.join(w[0] for w in ws))}\n")
    except ValueError as e:
        sys.exit(str(e))
    if parse(ref)[0] in OT:
        print("Note: English verse numbers are used. A Hebrew Bible may number this verse differently.\n")
    if "--brief" not in sys.argv:
        for w, root, morph in ws:
            num, e = lexicon(root) if root != "-" else (None, None)
            here = " ARAMAIC" if morph.startswith("A") and parse(ref)[0] in OT else ""
            e = e or {}
            print(f"{w}  <{e.get('lemma', root)}, {num or '?'}>  {morph}{here}\n    {e.get('strongs_def', '').strip()} | KJV: {e.get('kjv_def', '')}")
