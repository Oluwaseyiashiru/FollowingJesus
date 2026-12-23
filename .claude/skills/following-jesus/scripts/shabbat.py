#!/usr/bin/env python3
"""The heading of a Shabbat service note, worked out from its Gregorian date.

    python3 shabbat.py 2026-12-26
    python3 shabbat.py --list 2026-09-12 2026-12-19     every Shabbat between two dates
    python3 shabbat.py --test
"""
import sys
from datetime import date, timedelta

LETTERS = [(400, "Tav"), (300, "Shin"), (200, "Resh"), (100, "Qof"), (90, "Tzadi"), (80, "Pe"), (70, "Ayin"), (60, "Samekh"), (50, "Nun"), (40, "Mem"),
           (30, "Lamed"), (20, "Kaf"), (10, "Yod"), (9, "Tet"), (8, "Chet"), (7, "Zayin"), (6, "Vav"), (5, "Hei"), (4, "Dalet"), (3, "Gimel"), (2, "Bet"), (1, "Aleph")]


def new_year(y):
    """1 Tishrei of Hebrew year y."""
    months = (235 * y - 234) // 19
    parts = 12084 + 13753 * months
    day = months * 29 + parts // 25920
    day += 3 * (day + 1) % 7 < 3  # the new year never falls on a Sunday, Wednesday or Friday
    return day


def start(y):
    a, b, c = new_year(y - 1), new_year(y), new_year(y + 1)
    return date.fromordinal(b - 1373427 + (2 if c - b == 356 else 1 if b - a == 382 else 0))


def hebrew(d):
    y = d.year + 3761
    while start(y) > d:
        y -= 1
    first, days = start(y), (start(y + 1) - start(y)).days
    leap = days > 380
    months = [("Tishrei", 30), ("Cheshvan", 30 if days % 10 == 5 else 29), ("Kislev", 29 if days % 10 == 3 else 30), ("Tevet", 29), ("Shevat", 30),
              *([("Adar I", 30), ("Adar II", 29)] if leap else [("Adar", 29)]),
              ("Nisan", 30), ("Iyyar", 29), ("Sivan", 30), ("Tammuz", 29), ("Av", 30), ("Elul", 29)]
    left = seq = (d - first).days + 1
    for name, n in months:
        if left <= n:
            return left, name, y, seq
        left -= n


def letters(n):
    if n % 100 in (15, 16):  # written Tet-Vav and Tet-Zayin, out of reverence for the Name
        return letters(n - n % 100) + [(9, "Tet"), (n % 100 - 9, "Vav" if n % 100 == 15 else "Zayin")]
    out = []
    for v, name in LETTERS:
        while n >= v:
            out.append((v, name))
            n -= v
    return out


QUARTERS = ["Tishrei Cheshvan Kislev", "Tevet Shevat Adar", "Nisan Iyyar Sivan", "Tammuz Av Elul"]


def heading(d):
    if d.weekday() != 5:
        raise SystemExit(f"{d} is a {d:%A}, not a Shabbat.")
    day, month, year, seq = hebrew(d)
    quarter = lambda x: next(i for i, q in enumerate(QUARTERS) if hebrew(x)[1].split()[0] in q)
    q, year_start = quarter(d), d - timedelta(seq - 1)
    sabbaths = [x for i in range(390) if (x := year_start + timedelta(i)).weekday() == 5 and hebrew(x)[2] == year]
    mine = [x for x in sabbaths if quarter(x) == q]
    return (f"Shabbat Service {sabbaths.index(d) + 1} · Quarter {q + 1}, {mine.index(d) + 1} of {len(mine)}\n"
            f"{day} {month} {year} · Sequence {seq} · {d.day} {d:%B %Y} (begins at sunset on {d - timedelta(1):%A %d %B})\n"
            f"Letters: {' + '.join(f'{n} ({v})' for v, n in letters(seq))}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--test"]:
        assert hebrew(date(2026, 12, 19)) == (9, "Tevet", 5787, 99) and "Service 15 · Quarter 2, 2 of 17" in heading(date(2026, 12, 19))
        assert "of 13" in heading(date(2026, 12, 5)) and hebrew(date(2027, 2, 13))[:2] == (6, "Adar I")
        print("ok")
    elif a[:1] == ["--list"]:
        d, end = map(date.fromisoformat, a[1:3])
        while d <= end:
            if d.weekday() == 5:
                print(heading(d), end="\n\n")
            d += timedelta(1)
    else:
        print(heading(date.fromisoformat(a[0])))
