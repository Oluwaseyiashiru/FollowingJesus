#!/usr/bin/env python3
"""Check every devotional and study, then rebuild MENU.md and the website in docs/.   python3 tools/build.py

Stops without writing anything if a page breaks a rule, and says which page and why.
"""
import json
import re, sys
from calendar import month_name
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".claude/skills/following-jesus/scripts"))
from scripture import bare, kjv, parse, words  # noqa: E402
import original  # noqa: E402
import site_pages  # noqa: E402
import teach  # noqa: E402

NEED = "date title scripture word topics situations quote_source sure".split()
SURE = {"Settled", "Likely", "Disputed"}
PARTS = ["## The word", "## Quote", *(f"## {w}" for w in site_pages.WALK)]  # in this order
LAYERS = [f"### {i}." for i in range(1, 6)]

SITE = "https://oluwaseyiashiru.com/followingjesus/"


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        return {}, text
    return dict(l.split(": ", 1) for l in m[1].splitlines() if ": " in l), m[2]


def problems(path, meta, body, study=False):
    need = [k for k in NEED if not (study and k == "date") and not (k == "quote_source" and "\n## Quote\n" not in body)]
    out = [f"missing '{k}'" for k in need if not meta.get(k)]
    if out:
        return out
    if meta["sure"] not in SURE:
        out.append(f"'sure' must be one of {sorted(SURE)}")
    if not study and path.stem != meta["date"]:
        out.append("the file name and date differ")
    full = study or "full_study" in meta
    parts = [p for p in PARTS if p != "## Quote" or "\n## Quote\n" in body]  # a day may have no quote
    out += [f"missing section {p!r}" for p in ([] if study else parts) + (LAYERS if full else []) if p not in body]
    if not study:
        at = [body.find(f"\n{p}\n") for p in parts]
        if at != sorted(at):
            out.append("the daily walk is out of order")
        if "**Already done.**" not in body:
            out.append("missing the 'Already done' line")
    if "How sure is this?" not in body:
        out.append("missing the 'How sure is this?' line")
    try:
        quoted = re.search(r"^> (.+?)$", body, re.M)[1]
        clean = lambda s: re.sub(r"\W+", " ", s).strip().lower()
        if any(clean(part) not in clean(kjv(meta["scripture"])) for part in quoted.split("...")):
            out.append("the first quoted verse does not match the KJV")
        if not study:
            held = re.search(r"## Meditate\n\n\*\*\*(.+?)\*\*\*", body)
            if not held or clean(held[1]) not in clean(kjv(meta["scripture"])):
                out.append("the words to meditate on are not in the KJV verse")
        found = {bare(w[0]) for w in words(meta["scripture"])}
        out += [f"{w} is not in {meta['scripture']}" for w in meta["word"].split(", ") if bare(w) not in found]
        if study:
            out += original.problems(meta, body)
            if teach.MAIN in body:
                out += teach.problems(meta, body)
    except (ValueError, KeyError, TypeError, StopIteration) as e:
        out.append(f"scripture check failed: {e}")
    return out


def loose(path, body):
    """A full study opens its verses and words from docs/s/<name>.json. Name every button that would open nothing."""
    text = (ROOT / "docs/s" / f"{path.stem}.json").read_text(encoding="utf-8")
    data = json.loads(text)
    told = body + text.replace('\\"', '"')
    words = set(re.findall(r'data-w="([^"]+)"', told)) - data["W"].keys()
    refs = {r for r in map(int, re.findall(r'data-r="(\d+)"', told)) if r >= len(data["R"]) or not data["V"].keys() & data["R"][r]["k"]}
    return [f"{x} opens nothing" for x in sorted(words) + sorted(refs)]


def main():
    days = {p: load(p) for p in sorted((ROOT / "devotionals").glob("*/*.md"))}
    year = {p: load(p) for p in sorted((ROOT / "devotionals/2027").glob("*/*.md"))}  # the dated year; the days above are the first year
    studies = {p: load(p) for p in sorted((ROOT / "studies").glob("*.md")) if p.stem != "README"}
    full = {p: load(p) for p in sorted((ROOT / "studies/full").glob("*.html"))}  # written out in NASB 1995, so only their buttons are checked
    private = ROOT / "private"  # the archive's own repo, when it is cloned here
    locked = {p: load(p) for p in sorted((private / "studies").glob("*.md"))}
    collections = {c: {p: load(p) for p in sorted((private / c).glob("*/*.md"))} for c in site_pages.COLLECTIONS} if private.exists() else {}
    for pages in collections.values():  # undated, so the file name stands in for the date
        pages.update({p: ({**m, "date": p.stem}, b) for p, (m, b) in pages.items()})
    bad = {p: e for d, s in ((days, False), (year, False), (studies, True), (locked, True), *((c, False) for c in collections.values())) for p, (m, b) in d.items() if (e := problems(p, m, b, s))}
    bad.update({p: e for p, (_, b) in full.items() if (e := loose(p, b))})
    read = {m.get("scripture") for m, _ in days.values()}
    for p, (m, _) in year.items():  # a new year opens new passages
        if m.get("scripture") in read:
            bad.setdefault(p, []).append(f"{m['scripture']} already has a day")
        read.add(m.get("scripture"))
    if bad:
        for p, e in bad.items():
            print(f"{p.relative_to(ROOT)}: {'; '.join(e)}")
        sys.exit(1)

    link = lambda p, m: f"[{m['title']}]({p.relative_to(ROOT).as_posix()})"
    lines = ["# Menu", "", "*Built by `tools/build.py`. Do not edit by hand.*", "",
             f"**{len(year)} of 365 days written for 2027 · {len(days)} days in the first year · {len(studies) + len(full)} separate studies**", "",
             "[2027](#2027) · [The first year](#the-first-year) · [By topic](#by-topic) · [By life situation](#by-life-situation) · "
             "[By Scripture](#by-scripture) · [Word studies](#word-studies)", "", "## 2027"]
    month = None
    for p, (m, _) in [*year.items(), *days.items()]:
        *y, mm, dd = m["date"].split("-")
        if (y, mm) != month:
            if not y and (not month or month[0]):
                lines += ["", "## The first year"]
            month = (y, mm)
            lines += ["", f"### {month_name[int(mm)]}", "", "| Day | Devotional | Scripture | Word |", "|---|---|---|---|"]
        star = " ★" if "full_study" in m else ""
        lines.append(f"| {int(dd)} | {link(p, m)}{star} | {m['scripture']} | {m['word']} |")
    lines += ["", "★ = full five-layer study"]
    both = {**year, **days, **studies}
    for head, key in (("By topic", "topics"), ("By life situation", "situations")):
        idx = defaultdict(list)
        for p, (m, _) in both.items():
            for t in m[key].split(", "):
                idx[t].append(link(p, m))
        lines += ["", f"## {head}", ""] + [f"- **{t}:** {' · '.join(idx[t])}" for t in sorted(idx, key=str.lower)]
    from scripture import NT, OT
    order = [*OT, *NT]
    key = lambda kv: (order.index(parse(kv[1][0]["scripture"])[0]), parse(kv[1][0]["scripture"])[1:])
    lines += ["", "## By Scripture", ""] + [f"- {m['scripture']}: {link(p, m)}" for p, (m, _) in sorted(both.items(), key=key)]
    lines += ["", "## Word studies", ""] + [f"- {link(p, m)} ({m['scripture']})" for p, (m, _) in studies.items()]
    lines += [f"- [{m['title']}]({SITE}s/{p.stem}.html), {m['about'][0].lower() + m['about'][1:]} ({m['scripture']})" for p, (m, _) in full.items()]
    (ROOT / "MENU.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    site_pages.write(ROOT, year, days, studies, full, collections)
    print(f"All pages passed. MENU.md and docs/ rebuilt: {len(year)} + {len(days)} days, {len(studies) + len(full)} studies, {sum(map(len, collections.values()))} collection pages.")


if __name__ == "__main__":
    main()
