#!/usr/bin/env python3
"""The Greek and Hebrew of every verse a study names, so that no scripture stands in English alone.

    python3 tools/original.py draft.md > studies/name.md

fills these marks in a draft, so that nobody types Greek or Hebrew by hand:
    {TEXT}                 the main verse in the original, its key words bold, then how it sounds
    {G1431}  {H539}        the word with that Strong's number, as it is written in the verse beside it
    {root G1431}           the same, with its dictionary form
    {G1431@Romans 5:17}    the same, from a verse you name
"""
import json, re, sys, unicodedata
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".claude/skills/following-jesus/scripts"))
from scripture import NT, OT, bare, fetch, kjv, parse, words  # noqa: E402

BOOKS = "|".join(sorted([*NT, *OT, "Psalm"], key=len, reverse=True))
REF = re.compile(rf"\b(?:{BOOKS}) \d+:\d+(?:-\d+)?(?!\d|:)")
SCRIPT = re.compile(r"[\u0370-\u03ff\u1f00-\u1fff\u0300-\u036f\u0591-\u05f4]+")
GREEK = dict(zip("αβγδεζηθικλμνξοπρσςτυφχψω", "a b g d e z ē th i k l m n x o p r s s t y ph ch ps ō".split()))
HEBREW = dict(zip("אבגדהוזחטיכךלמםנןסעפףצץקרשת", "' v g d h v z ch t y kh kh l m m n n s ' f f ts ts q r sh t".split()))
VOWEL = dict(zip("\u05b1\u05b2\u05b3\u05b4\u05b5\u05b6\u05b7\u05b8\u05b9\u05ba\u05bb\u05c7", "eaoieeaaoouo"))


SHORT_O = [("aznekh", "oznekh"), ("chakhm", "chokhm"), ("shamrem", "shomrem"), ("qalle'o", "qal'o")]  # shortcut: one vowel sign has two sounds, so words with the short o are listed. Add one when a study needs it


def written(word):
    """The word without chant marks and edition signs."""
    word = "".join(c for c in unicodedata.normalize("NFD", word) if not 0x0591 <= ord(c) <= 0x05AF and c not in "\u05bd⸀⸁⸂⸃⸄⸅⟦⟧")
    return unicodedata.normalize("NFC", word)


def greek(word):
    out, last = "", ""
    cells = re.findall(r"(\w)([\u0300-\u036f]*)", unicodedata.normalize("NFD", word))
    for i, (c, marks) in enumerate(cells):
        low = c.lower()
        s = GREEK.get(low, c)
        if low == "υ" and last and last in "αεοη" and "\u0308" not in marks:
            s = "u"
        if low == "υ" and i + 1 < len(cells) and cells[i + 1][0] == "ι":
            s = "u"
        if low == "γ" and i + 1 < len(cells) and cells[i + 1][0] in "γκχξ":
            s = "n"
        if "\u0314" in marks:
            if low == "ρ":
                s = "rh"
            elif i and i == 1 and low in "ιυ":  # the breathing stands on the second letter of a pair
                out = "H" + out.lower() if out[0].isupper() else "h" + out
            else:
                s = "h" + s
        out += s[0].upper() + s[1:] if c.isupper() else s
        last = low
    return out


def hebrew(word):
    cells = re.findall(r"([\u05d0-\u05ea])([\u05b0-\u05c7]*)", unicodedata.normalize("NFD", word))
    bases = "".join(c for c, _ in cells)
    if bases.endswith("יהוה"):
        pre = hebrew("".join(c + m for c, m in cells[:-4]))
        return f"{pre}-YHWH" if pre else "YHWH"
    out, before, shewa = "", "", False  # before: the vowel under the letter before
    for i, (c, m) in enumerate(cells):
        end, dot = i == len(cells) - 1, "\u05bc" in m
        v = next((VOWEL[x] for x in m if x in VOWEL), "")
        if c == "ו" and dot and not v and "\u05b0" not in m and (not before or end):
            out, before, shewa = out + "u", "u", False
            continue
        if c == "ו" and v == "o" and i and not before:
            out, before, shewa = out + "o", "o", False
            continue
        if c == "י" and not v and not dot and "\u05b0" not in m and (before in ("i", "e") or before == "a" and bases[i:] == "יו" and not cells[-1][1]):
            continue
        if c == "א" and not v:
            before = ""
            continue
        s = {"ב": "b", "כ": "k", "ך": "k", "פ": "p"}.get(c, HEBREW[c]) if dot else HEBREW[c]
        if c == "ש" and "\u05c2" in m:
            s = "s"
        if s == "'" and (not i or not v and end):
            s = ""
        double = dot and before and not shewa and i and c not in "אהחער"
        if double and len(s) == 1:
            s *= 2
        if bases[-2:] == "כל" and len(bases) < 4 and c == "כ" and "\u05b8" in m:
            v = "o"
        if end and "\u05b7" in m and c in "חעה" and before and before != "a":
            out, before = out + "a" + s, ""
            continue
        now = "\u05b0" in m
        said = "e" if now and not end and (not i or shewa or double) else ""
        out, before, shewa = out + s + v + said, v, now and not said
    for a, o in SHORT_O:
        out = out.replace(a, o)
    return out


def sound(word):
    """A Hebrew word written without vowels has no sound to give."""
    if re.search("[\u05d0-\u05ea]", word):
        return hebrew(word) if re.search("[\u05b0-\u05bc]", unicodedata.normalize("NFD", word)) else ""
    return greek(word)


@lru_cache(maxsize=None)
def strongs(lang):
    s = fetch(f"openscriptures/strongs/master/{lang}/strongs-{lang}-dictionary.js")
    return json.loads(s[s.index('{"'):s.rindex("}") + 1])


def plain(word):
    return re.sub("[\u0300-\u036f]", "", bare(word))


@lru_cache(maxsize=None)
def verse(ref):
    """[(word as written, root as scripture.py gives it)]"""
    found = [(written(w), root) for w, root, _ in words(ref)]
    if not found:
        raise ValueError(f"{ref} was not found in the original")
    return found


def hard(lemma):
    """Strong's leaves the dot out of some roots, and a word begins hard: barakh, not varakh."""
    return re.sub("^([בכפ])(?![\u05b0-\u05c7]*\u05bc)", "\\1\u05bc", lemma)


def pick(mark, refs):
    """The written word and the dictionary form for a Strong's number, from the first of refs that has it."""
    number, _, nth = mark.partition("#")
    lemma = strongs("greek" if number[0] == "G" else "hebrew")[number]["lemma"]
    for ref in refs:
        hits = [w for w, root in verse(ref) if root == number or bare(root) == bare(lemma)]
        hits = hits or [w for w, root in verse(ref) if root[0] != "H" and plain(root)[:6] == plain(lemma)[:6]]  # Strong's spells some roots with another ending or accent
        if len(hits) >= int(nth or 1):
            return re.sub(r"[^\w\u0300-\u036f\u05b0-\u05c7]", "", hits[int(nth or 1) - 1]), hard(unicodedata.normalize("NFC", lemma))
    have = {ref: " ".join(f"{w}<{root}>" for w, root in verse(ref)) for ref in refs}
    raise ValueError(f"{mark} ({lemma}) is not in {have}")


def fill(text):
    main = re.search(r"^scripture: (.+)$", text, re.M)[1]
    keys = [pick(k, [main])[0] for k in re.findall(r"\{root ([GH]\d+(?:#\d)?)\}", text)]

    def mark(m, refs):
        ref = [m[3]] if m[3] else refs
        word, lemma = pick(m[2], ref)
        return f"**{sound(word)}** ({word}, root *{sound(lemma)}*, {lemma})" if m[1] else f"**{word}** (*{sound(word)}*)"

    def whole():
        script, said = [], []
        for w, _ in verse(main):
            core = re.sub(r"[^\w\u0300-\u036f\u05b0-\u05c7]", "", w)
            star = "**" if core in keys else ""
            script.append(w.replace(core, f"{star}{core}{star}") if core else w)
            said.append(f"{star}{sound(w)}{star}")
        return f"> {' '.join(script)}\n\n*{' '.join(x for x in said if x)}*"

    out = []
    for line in text.splitlines():
        refs = (REF.findall(line) if line.startswith("|") else []) or [main]
        line = re.sub(r"\{(root )?([GH]\d+(?:#\d)?)(?:@([^}]+))?\}", lambda m: mark(m, refs), line)
        out.append(line.replace("{TEXT}", whole()) if "{TEXT}" in line else line.replace("{KEYS}", ", ".join(keys)))
    return "\n".join(out) + "\n"


def named(meta, body):
    """Every verse a study names besides its own, once each, in the order they come."""
    return [r for r in dict.fromkeys(REF.findall(body)) if r != meta["scripture"]]


def problems(meta, body):
    """A Greek or Hebrew word in a table must be in a verse of its own row, and every row that names a verse must have one."""
    out = []
    for line in body.splitlines():
        refs = REF.findall(line) if line.startswith("|") else []
        if refs:
            have = {bare(w) for r in refs for w, _ in verse(r)}
            seen = SCRIPT.findall(line)
            out += [f"{w} is not in {', '.join(refs)}" for w in seen if bare(w) not in have]
            if "group" in meta and not seen:
                out.append(f"{', '.join(refs)} has no word in the original beside it")
    for r in named(meta, body):
        verse(r)
    return out


def section(meta, body):
    """The closing part of a study: each verse opens to its original, how it sounds, and the KJV."""
    rows = "".join(f'<details><summary>{r}</summary><p>{" ".join(w for w, _ in verse(r))}</p>'
                   f'<p><em>{" ".join(sound(w) for w, _ in verse(r))}</em></p><p>{kjv(r)}</p></details>' for r in named(meta, body))
    return f'<h2>The Scriptures in their own language</h2><p>Choose a verse to read it in Greek or Hebrew, with how it sounds and the KJV.</p><div class="own">{rows}</div>'


if __name__ == "__main__":
    # the marks are easy to get wrong by one letter, so prove the hard cases each time
    assert sound(hard("בָרַךְ")) == "barakh" and hard("בָּרָא") == "בָּרָא"
    assert (greek("υἱός"), greek("ἁγία"), greek("ἄγγελος"), greek("Ἰησοῦ"), greek("εὑρίσκω")) == ("huios", "hagia", "angelos", "Iēsou", "heuriskō")
    assert (hebrew("שָׁלוֹם"), hebrew("רוּחַ"), hebrew("דָּבָר"), hebrew("יְהוָה"), hebrew("מִצְוָה"), hebrew("יִהְיוּ"), hebrew("וְהָיוּ"), hebrew("פָּנָיו"), hebrew("שָׁאוּל"), sound("הוּא")) == ("shalom", "ruach", "davar", "YHWH", "mitsvah", "yihyu", "vehayu", "panav", "shaul", "hu")
    print(fill(Path(sys.argv[1]).read_text(encoding="utf-8")), end="")
