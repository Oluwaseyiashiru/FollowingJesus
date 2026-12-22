"""The drawings and the two journeys: twelve places in one day, and 366 days on one road.

Every drawing stands on y=0, goes up into negative y, and is about 150 wide.
Colours that must change with the hour are CSS variables, set by site.js as the world turns.
"""
import math
from calendar import month_name

GLOW = "#ffd257"


def box(x, y, w, h, c="--stone"):
    return f'<path d="M{x} {y}v{-h}h{w}v{h}z" fill="var({c})"/>'


def door(x, y, w=16, h=30, c=GLOW):
    return f'<path d="M{x} {y}v{-(h - w / 2)}a{w / 2} {w / 2} 0 0 1 {w} 0v{h - w / 2}z" fill="{c}"/>'


def house(x, w, h, lit=True):
    return (box(x, 0, w, h) + box(x - 3, -h, w + 6, 6, "--stone2") + box(x + w * .7, 0, w * .3, h, "--stone2")
            + door(x + w * .18, 0, 15, 28, GLOW if lit else "#2b2140"))


def tree(x, s=1):
    return (f'<g transform="translate({x} 0) scale({s})"><path d="M-4 0q3-16-1-34h9q-2 18 3 34z" fill="var(--wood)"/>'
            '<path d="M-30-38c-6-18 10-26 18-24 2-16 26-16 28-2 16-4 22 18 10 26-16 8-44 8-56 0z" fill="var(--leaf)"/>'
            '<path d="M-22-42c0-10 12-12 16-8-4 8-10 8-16 8z" fill="var(--leaf2)"/></g>')


def palm(x, s=1, flip=1):
    fronds = "".join(f'<path d="M1-76Q{x1} {y1} {x2} {y2}Q{x1 * .7:.0f} {y1 + 14} 1-76z" fill="var(--leaf{n})"/>'
                     for x1, y1, x2, y2, n in ((-16, -92, -34, -46, "2"), (18, -92, 34, -46, "2"), (-30, -98, -48, -68, ""), (32, -98, 50, -68, ""), (6, -112, 24, -106, "2")))
    return (f'<g transform="translate({x} 0) scale({s * flip} {s})"><path d="M-5 0q6-38 2-76h7q2 40 5 76z" fill="var(--wood)"/>{fronds}</g>')


def person(x, y=0, c="#e4572e", skin="#6b3f2a", s=1.0, wrap="", up=False, delay=0):
    """A robed figure walking to the right."""
    arm = ('<path d="M-3-31l-9-15M4-31l9-15" stroke="{0}" stroke-width="4.5" stroke-linecap="round"/>' if up else
           '<path class="arm" d="M1-30l7 13" stroke="{0}" stroke-width="4.5" stroke-linecap="round"/>').format(c)
    head = f'<path d="M-7-44a7 7 0 0 1 14-1q-2-4-7-3t-7 10z" fill="{wrap}"/>' if wrap else ""
    return (f'<g transform="translate({x} {y}) scale({s})"><g class="p" style="--d:{delay}s">'
            f'<path class="l1" d="M-2-10v10h5" stroke="{skin}" stroke-width="4" fill="none"/><path class="l2" d="M2-10v10h5" stroke="{skin}" stroke-width="4" fill="none"/>'
            f'<path d="M-6-36q6-4 12 0l5 30h-22z" fill="{c}"/>{arm}<circle cx="0" cy="-43" r="6.6" fill="{skin}"/>{head}</g></g>')


def flame(x, y, s=1):
    return f'<path class="fl" transform="translate({x} {y}) scale({s})" d="M0 0c-9-3-8-12-2-18 0 5 4 5 3-3 8 6 10 18-1 21z" fill="#ff8a2a"/>'


CROSS = lambda x, h, c="--wood": f'<path d="M{x - 3.5} 0v{-h}h7v{h}zM{x - h * .27:.0f} {-h * .74:.0f}h{h * .54:.0f}v-7h{-h * .54:.0f}z" fill="var({c})"/>'
ROCKS = '<path d="M-78 0l10-22 18-6 14 28zM40 0l8-30 20-8 16 38z" fill="var(--stone2)"/>'
HILL = '<path d="M-86 0Q-40-34 0-40T86 0z" fill="var(--hill)"/>'

ART = {
    "door": house(-74, 44, 50) + house(-22, 54, 76) + house(40, 40, 44) + person(-34, 2, "#2f6fde", s=.8) + person(28, 2, "#c43c6e", "#4a2b1c", .8, "#ffd257") + person(44, 2, "#2f9e6e", "#7a4a30", .75),
    "roof": box(-58, 0, 116, 62) + box(-62, -62, 124, 7, "--stone2") + door(-40, 0, 18, 34, "#2b2140") + "".join(f'<path d="M{x} 0h16v{-10}h-16z" fill="var(--stone2)"/>' for x in ()) +
            '<path d="M22 0h10v-14h10v-14h10v-14h10v-20h-40z" fill="var(--stone2)"/>' + f'<g transform="translate(0 -69)">{person(-22, 0, "#7046b8", s=.85)}<circle cx="6" cy="-16" r="22" fill="{GLOW}" opacity=".25"/><path d="M0 0h12l-3-9h-6z" fill="var(--wood)"/>{flame(6, -8, .7)}</g>',
    "mount": '<path d="M-96 0L-30-92-12-76 14-112 96 0z" fill="var(--hill)"/><path d="M-30-92l-20 28 14-4 8 12 16-20zM14-112l-18 25 14-3 8 10 14-8z" fill="var(--stone)"/>' + f'<circle cx="14" cy="-124" r="26" fill="{GLOW}" opacity=".28"/><circle cx="14" cy="-122" r="7" fill="{GLOW}"/>',
    "prison": box(-66, 0, 132, 78, "--stone2") + "".join(box(x, -78, 18, 10, "--stone2") for x in (-66, -28, 10, 48)) + "".join(f'<path d="M{x} -26v-26h26v26z" fill="{GLOW}"/><path d="M{x + 8} -26v-26M{x + 17} -26v-26" stroke="#2b2140" stroke-width="3.5"/>' for x in (-52, 26)) + '<path d="M-14 0v-40h28v40z" fill="#2b2140"/><path d="M14-40l20 7v40l-20-7z" fill="var(--wood)"/>' + '<g fill="#fff"><path d="M-50-104v16a5 4 0 1 1-3-4v-16l14-4v16a5 4 0 1 1-3-4v-9z"/><path d="M34-118v16a5 4 0 1 1-3-4v-16h9v4z"/></g>',
    "sea": '<path d="M-110 4Q0-26 110 4z" fill="var(--water)"/><path d="M-100-4q12-16 26 0t26 0 26 0 26 0 26 0 26 0 26 0v10h-182z" fill="var(--water)"/><g class="boat"><path d="M-44-20h84q-8 24-28 24h-30q-20 0-26-24z" fill="var(--wood)"/><path d="M-4-22v-74l40 62z" fill="var(--sail)"/><path d="M-9-22v-62l-24 54z" fill="var(--sail2)"/></g>' + '<path d="M-104 2q12-12 24 0t24 0 24 0 24 0 24 0 24 0 24 0 24 0v8h-192z" fill="var(--foam)" opacity=".75"/>',
    "alone": '<path d="M-90 0q6-34 34-30 6-30 34-18 24-10 26 48z" fill="var(--stone2)"/>' + tree(44, 1.15) + f'<circle cx="-34" cy="-66" r="24" fill="{GLOW}" opacity=".3"/><circle cx="-34" cy="-60" r="7" fill="{GLOW}"/>',
    "tomb": '<path d="M-92 0q0-78 66-84 78 2 104 84z" fill="var(--stone2)"/>' + f'<circle cx="-14" cy="-26" r="44" fill="{GLOW}" opacity=".35"/><path d="M-38 0v-28a24 24 0 0 1 48 0v28z" fill="#fff2b8"/><circle cx="42" cy="-27" r="27" fill="var(--stone)"/><path d="M42-46a19 19 0 0 1 19 19" stroke="var(--stone2)" stroke-width="4" fill="none"/>' + tree(-84, .7),
    "fire": house(-60, 120, 72) + "".join(f'<path d="M{x} -34v-14a7 7 0 0 1 14 0v14z" fill="{GLOW}"/>' for x in (-22, 2)) + "".join(flame(x, -80 - abs(x) * -.12, 1.15) for x in (-44, -22, 0, 22, 44)),
    "well": palm(-58, 1.25) + '<path d="M-26 0v-28h56v28z" fill="var(--stone)"/><ellipse cx="2" cy="-28" rx="28" ry="7" fill="var(--stone2)"/><ellipse cx="2" cy="-28" rx="21" ry="4.5" fill="var(--water)"/><path d="M-22-28v-44M26-28v-44M-28-72h60" stroke="var(--wood)" stroke-width="5"/><path d="M2-72v30" stroke="var(--wood)" stroke-width="2"/>' + person(54, 2, "#c43c6e", "#5a3422", 1, "#ffd257") + '<path d="M62-52q-8-10 0-14h8q8 4 0 14z" fill="#d9713c"/>',
    "cross": '<path d="M-104 0Q-50-22-28-52 0-66 30-52 54-20 104 0z" fill="var(--hill)"/>' + f'<g transform="translate(-44 -32)">{CROSS(0, 62, '--stone2')}</g><g transform="translate(46 -34)">{CROSS(0, 60, '--stone2')}</g><g transform="translate(0 -56)"><circle cy="-62" r="52" fill="{GLOW}" opacity=".3"/>{CROSS(0, 92, "--sail")}</g>',
    "come": tree(-56, 1.3) + house(-16, 82, 58) + '<path d="M-22-58l48-22 46 22z" fill="var(--cloth)"/>',
    "table": house(-76, 54, 62) + f'<circle cx="26" cy="-34" r="42" fill="{GLOW}" opacity=".22"/>' + '<path d="M-12 0v-24M66 0v-24" stroke="var(--wood)" stroke-width="6"/><path d="M-20-24h94v-7h-94z" fill="var(--wood)"/><ellipse cx="16" cy="-36" rx="13" ry="7" fill="#e3a04f"/><path d="M42-31h12l-3-14h-6z" fill="#fff"/><path d="M28-31q-3-9 3-14M31-45" stroke="#fff" stroke-width="0"/>' + flame(28, -70, .1),
    # the year road
    "shore": '<path d="M-100 0Q0-18 104 0v8h-204z" fill="var(--water)"/><path d="M-62-10h92q-8 24-28 24h-36q-20 0-28-24z" fill="var(--wood)"/><path d="M-16-12v-66l40 54z" fill="var(--sail)"/>' + '<path d="M44-4q22-34 46-8l8 14h-60z" fill="none" stroke="var(--stone2)" stroke-width="3"/><path d="M52-6l34 6M56-14l36 10M66-22l20 22M80-24l-16 24" stroke="var(--stone2)" stroke-width="2"/>',
    "rock": '<path d="M-96 0l6-60 34-34 40 12 34-28 46 30 22 80z" fill="var(--stone2)"/><path d="M-96 0l6-60 34-34 14 40-22 54zM18-110l-8 44 26 66h50l-22-80z" fill="var(--stone)"/><path d="M-22 0v-22a16 16 0 0 1 32 0v22z" fill="#2b2140"/>' + tree(-70, .6),
    "home": house(-82, 60, 60) + '<path d="M-22 0q40-16 118-6v6z" fill="var(--stone)"/>' + person(2, 2, "#2f6fde", "#5a3422", 1.15, "#fff", True) + person(40, 2, "#d9713c", "#5a3422", 1),
    "wind": house(-60, 120, 72) + "".join(flame(x, -80, 1.15) for x in (-44, -22, 0, 22, 44)) + '<g fill="none" stroke="var(--foam)" stroke-width="5" stroke-linecap="round"><path d="M-104-96q30-18 54-4t10-22"/><path d="M36-112q26 12 58-6"/></g>',
    "way": tree(-70, .9) + '<path d="M-40 0q20-40 60-44t60-20l8 5q-34 20-62 24T0 0z" fill="var(--stone)"/>' + "".join(person(x, -10, c, k, .8, w) for x, c, k, w in ((-6, "#2f6fde", "#5a3422", ""), (18, "#2f9e6e", "#7a4a30", "#ffd257"))) + f'<circle cx="52" cy="-44" r="26" fill="{GLOW}" opacity=".35"/><circle cx="52" cy="-42" r="8" fill="{GLOW}"/>',
    "praise": '<path d="M-86 0v-8h172v8z" fill="var(--stone)"/>' + "".join(person(x, -8, c, k, 1.05, w, True) for x, c, k, w in ((-58, "#c43c6e", "#5a3422", ""), (-30, "#2f6fde", "#7a4a30", ""), (0, "#f2a516", "#4a2b1c", ""), (30, "#2f9e6e", "#6b3f2a", ""), (58, "#7046b8", "#5a3422", "#ffd257"))),
    "ship": '<path d="M-100 2q14-14 28 0t28 0 28 0 28 0 28 0 28 0 28 0v10h-196z" fill="var(--water)"/><path d="M-70-34q8 4 20 4h84q22 0 34-22-2 44-38 52h-66q-30-2-34-34z" fill="var(--wood)"/><path d="M0-34v-90" stroke="var(--wood)" stroke-width="5"/><path d="M-38-114h78q14 34 0 64h-78q14-30 0-64z" fill="var(--sail)"/>',
    "tent": '<path d="M-84 0L-14-84 0-78 70 0z" fill="var(--cloth)"/><path d="M-14-84L-44 0h42z" fill="#2b2140"/><path d="M-14-84L20 0h50z" fill="var(--cloth2)"/>' + person(82, 2, "#2f6fde", "#6b3f2a", 1) + '<path d="M92-22l24-10v12l-24 10z" fill="var(--cloth)"/>',
    "purple": house(-70, 78, 70) + '<path d="M14-66h72" stroke="var(--wood)" stroke-width="5"/><path d="M20-66h26v44q-13 8-26 0zM52-66h28v34q-14 8-28 0z" fill="#8b3fc0"/><path d="M84 0v-68" stroke="var(--wood)" stroke-width="5"/>' + person(50, 2, "#c43c6e", "#4a2b1c", .95, "#8b3fc0"),
    "city": f'<circle cx="0" cy="-60" r="104" fill="{GLOW}" opacity=".28"/><circle cx="0" cy="-60" r="70" fill="{GLOW}" opacity=".4"/>' + "".join(f'<path d="M{x} 0v{-h}h{w}v{h}z" fill="{c}"/>' for x, w, h, c in ((-88, 26, 62, "#fff0bf"), (-62, 28, 92, "#ffe089"), (-34, 22, 120, "#fff6da"), (12, 22, 128, "#fff6da"), (34, 28, 96, "#ffe089"), (62, 26, 66, "#fff0bf"))) + '<path d="M-14 0v-52a14 14 0 0 1 28 0v52z" fill="#fff"/>' + "".join(f'<path d="M{x} 0v-24a7 7 0 0 1 14 0v24z" fill="#fff"/>' for x in (-56, 42)),
}

# minutes after 6 PM, drawing, title, hour, place, words copied from the KJV, reference
DAY = [
    (14, "door", "The whole city came to the door", "sunset", "Capernaum", "And at even, when the sun did set, they brought unto him all that were diseased.", "Mark 1:32"),
    (135, "roof", "He came by night with a question", "by night", "Jerusalem", "Rabbi, we know that thou art a teacher come from God.", "John 3:2"),
    (245, "mount", "All night with His Father", "through the night", "a mountain", "He went out into a mountain to pray, and continued all night in prayer to God.", "Luke 6:12"),
    (360, "prison", "They sang at midnight", "midnight", "Philippi", "And at midnight Paul and Silas prayed, and sang praises unto God: and the prisoners heard them.", "Acts 16:25"),
    (560, "sea", "He came to them on the water", "the fourth watch", "the Sea of Galilee", "And in the fourth watch of the night Jesus went unto them, walking on the sea.", "Matthew 14:25"),
    (655, "alone", "He rose before the day", "a great while before day", "a solitary place", "He went out, and departed into a solitary place, and there prayed.", "Mark 1:35"),
    (735, "tomb", "The tomb was open", "sunrise", "the garden", "They came unto the sepulchre at the rising of the sun.", "Mark 16:2"),
    (900, "fire", "The Spirit came", "the third hour, about 9 am", "Jerusalem", "For these are not drunken, as ye suppose, seeing it is but the third hour of the day.", "Acts 2:15"),
    (1080, "well", "He sat down, tired, by the well", "the sixth hour, about noon", "Sychar", "Jesus therefore, being wearied with his journey, sat thus on the well.", "John 4:6"),
    (1260, "cross", "It is finished", "the ninth hour, about 3 pm", "Golgotha", "He said, It is finished: and he bowed his head, and gave up the ghost.", "John 19:30"),
    (1330, "come", "Come and see", "the tenth hour, about 4 pm", "by the Jordan", "They came and saw where he dwelt, and abode with him that day.", "John 1:39"),
    (1392, "table", "Stay with us", "toward evening", "Emmaus", "Abide with us: for it is toward evening, and the day is far spent.", "Luke 24:29"),
]

YEAR = [
    ("shore", "Hearing the Son", "The shore of Galilee", "Follow me, and I will make you fishers of men.", "Matthew 4:19"),
    ("rock", "Who Jesus is", "Caesarea Philippi", "Thou art the Christ, the Son of the living God.", "Matthew 16:16"),
    ("cross", "The finished work", "Golgotha", "It is finished.", "John 19:30"),
    ("tomb", "New creation", "The garden", "Jesus saith unto her, Mary.", "John 20:16"),
    ("home", "Children of the Father", "The road home", "His father saw him, and had compassion, and ran.", "Luke 15:20"),
    ("wind", "The Holy Spirit", "Jerusalem", "They were all filled with the Holy Ghost.", "Acts 2:4"),
    ("way", "The renewed mind", "The Emmaus road", "Then opened he their understanding.", "Luke 24:45"),
    ("praise", "Prayer and ministering to the Lord", "Antioch", "They ministered to the Lord, and fasted.", "Acts 13:2"),
    ("ship", "Guidance and obedience", "Troas", "Come over into Macedonia, and help us.", "Acts 16:9"),
    ("tent", "Work, money and service", "Corinth", "By their occupation they were tentmakers.", "Acts 18:3"),
    ("purple", "Home, church and nation", "Philippi", "Come into my house, and abide there.", "Acts 16:15"),
    ("city", "Endurance and hope", "The City", "The glory of God did lighten it, and the Lamb is the light thereof.", "Revelation 21:23"),
]

CROWD = [("#2f6fde", "#5a3422", "", 1), ("#f2a516", "#6b3f2a", "#c43c6e", .95), ("#c43c6e", "#4a2b1c", "", 1.05), ("#2f9e6e", "#7a4a30", "", .7),
         ("#7046b8", "#5a3422", "#ffd257", 1), ("#e4572e", "#8a5638", "", .98), ("#17a2b8", "#4a2b1c", "#fff", .94), ("#d94f8a", "#6b3f2a", "", .66),
         ("#4f7d2a", "#5a3422", "", 1.04), ("#f27d16", "#3f2418", "", 1), ("#2747a8", "#7a4a30", "#f2a516", .96), ("#b8324f", "#5a3422", "", 1)]
LEAD = f'<g class="lead"><circle r="58" fill="{GLOW}" opacity=".16"/><circle r="34" fill="{GLOW}" opacity=".3"/><circle r="17" fill="#ffe9a3"/><circle r="9" fill="#fff"/></g>'
R = 620


def crowd(n=12, gap=23):
    """The first person walks nearest the light; the last one joins at the back."""
    return "".join(f'<g class="who">{person(-i * gap, (i % 3) * 6, c, k, s, w, delay=-(i * .17))}</g>' for i, (c, k, w, s) in reversed(list(enumerate(CROWD[:n]))))


def at(angle, inner, cls="", y=R):
    return f'<g{f" class={cls}" if cls else ""} data-a="{angle:.1f}" transform="rotate({angle:.1f}) translate(0 {-y})">{inner}</g>'


def world():
    """The turning world: a circle with the day's twelve places around its edge."""
    places = "".join(at(m / 4, ART[a], "place") for m, a, *_ in DAY)
    # trees and stones stand only where there is room between two places
    taken, scenery = [m / 4 for m, *_ in DAY], ""
    for i in range(72):
        a = i * 5 + 1.5
        if min(abs((a - t + 180) % 360 - 180) for t in taken) > 9:
            k = i * 7 % 5
            scenery += at(a, [palm(0, .8), tree(0, .8), '<path d="M-18 0l6-14 14-4 14 18z" fill="var(--stone2)"/>', tree(0, .55), palm(0, 1, -1)][k], "place")
    marks = "".join(at(i * 3, '<path d="M-14 0h16" stroke="var(--dust)" stroke-width="3" stroke-linecap="round"/>', y=R - 31) for i in range(120))
    hills = "".join(f'<ellipse cx="{math.sin(math.radians(a)) * (R - 30):.0f}" cy="{-math.cos(math.radians(a)) * (R - 30):.0f}" rx="{w}" ry="{h}" transform="rotate({a} {math.sin(math.radians(a)) * (R - 30):.0f} {-math.cos(math.radians(a)) * (R - 30):.0f})"/>'
                    for a, w, h in ((i * 17.14, 120 + i * 37 % 70, 90 + i * 53 % 60) for i in range(21)))
    return f"""<svg class="world" viewBox="-600 -1060 1200 700" preserveAspectRatio="xMidYMid slice" role="img" aria-label="People walking behind a light along a road that goes round a small world. The sky changes from evening to night, morning and day.">
<g id="stars"></g>
<circle id="moon" r="26" fill="#eef3ff"/><g id="sun"><circle r="74" fill="#fff" opacity=".18"/><circle r="42" fill="#fff3c4"/></g>
<g id="far" fill="var(--far)">{hills}</g>
<g id="spin">{scenery}{places}<circle r="{R + 1}" fill="var(--ground)"/><circle r="{R - 18}" fill="none" stroke="var(--road)" stroke-width="42"/>{marks}<circle r="{R - 64}" fill="var(--ground2)"/></g>
<g transform="translate(-58 {-R + 14})">{crowd()}<g transform="translate(74 -34)">{LEAD}</g></g>
</svg>"""


def day_list(esc):
    return "".join(f'<li data-m="{m}"><button type="button"><b>{esc(t)}</b><span>{esc(h[0].upper() + h[1:])}, {esc(p)}</span></button>'
                   f'<q>{esc(q)}</q> <cite>{r}</cite></li>' for m, _, t, h, p, q, r in DAY)


W, STEP, TOP = 800, 300, 170
END = TOP + 12 * STEP + 190


def road(t):
    """A point on the year's road, t from 0 (1 January) to 12 (the end of December)."""
    return 400 - 285 * math.cos(math.pi * t), TOP + t * STEP


def year_map(metas):
    """366 days on one road, from the shore to the City. The lists in year.html are the way in for keyboards and screen readers."""
    n = len(metas)
    pts = [road(i / 40) for i in range(481)]
    line = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + f"C115 {END - 60} 190 {END} 350 {END}"
    dots, spots = "", ""
    for m in metas:
        mm, dd = map(int, m["date"].split("-"))
        days = sum(x["date"].startswith(m["date"][:2]) for x in metas)
        x, y = road(mm - 1 + (dd - .5) / days)
        dots += f'<a href="d/{m["date"]}.html" tabindex="-1" data-k="{m["date"]}"><title>{dd} {month_name[mm]}</title><circle cx="{x:.0f}" cy="{y:.0f}" r="6"/></a>'
    for i, (art, theme, *_) in enumerate(YEAR):
        # each bend leaves open ground on one side, so a month's picture and name stand there together
        x, y = (590, TOP + i * STEP) if i % 2 == 0 else (210, TOP + i * STEP)
        if art == "city":
            spots += f'<a class="spot" href="year.html#m{i + 1}" tabindex="-1"><g transform="translate(470 {END + 12}) scale(1.7)">{ART[art]}</g></a>'
        else:
            spots += f'<a class="spot" href="year.html#m{i + 1}" tabindex="-1"><g transform="translate({x} {y + 22}) scale(1.1)">{ART[art]}</g></a>'
        spots += f'<g transform="translate({754 if x > 400 else 46} {y + 26}) scale(.9)">{palm(0) if i % 3 else tree(0)}</g>'
        spots += f'<g transform="translate({x} {y + 72})" text-anchor="middle"><text class="mon">{month_name[i + 1]}</text><text y="33" class="th">{theme}</text></g>'
    h = END + 70
    waves = "".join(f'<path d="M{x} {y}q12-10 24 0t24 0" />' for x, y in ((40, 60), (150, 100), (330, 50), (480, 88), (620, 44), (700, 110)))
    return f"""<svg class="map" viewBox="0 0 {W} {h}" aria-hidden="true">
<defs><linearGradient id="land" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a9fd0"/><stop offset=".035" stop-color="#2a9fd0"/><stop offset=".045" stop-color="#f3d9a0"/><stop offset=".1" stop-color="#9ccc7a"/><stop offset=".22" stop-color="#c9b27c"/><stop offset=".34" stop-color="#7cc28a"/><stop offset=".5" stop-color="#e9b872"/><stop offset=".62" stop-color="#86c9a5"/><stop offset=".72" stop-color="#6fbfd6"/><stop offset=".8" stop-color="#e8bb7e"/><stop offset=".9" stop-color="#f3a76b"/><stop offset="1" stop-color="#ffd257"/></linearGradient></defs>
<rect width="{W}" height="{h}" fill="url(#land)"/><g fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".5">{waves}</g>
<path d="{line}" fill="none" stroke="#7a4b23" stroke-opacity=".22" stroke-width="52" stroke-linecap="round" transform="translate(0 7)"/>
<path d="{line}" fill="none" stroke="#fff4d6" stroke-width="44" stroke-linecap="round"/>
<path id="gone" d="{line}" fill="none" stroke="#ffb930" stroke-width="44" stroke-linecap="round" stroke-dasharray="0 99999"/>
{spots}<g class="dots">{dots}</g>
<g id="here" hidden>{crowd(4, 21)}<g transform="translate(34 -32) scale(.72)">{LEAD}</g></g>
</svg>"""


def strip(month):
    """The horizon at the top of a day's page, with that month's place on it."""
    art = ART[YEAR[month - 1][0]]
    return (f'<svg class="strip" viewBox="-600 -170 1200 214" preserveAspectRatio="xMidYMax slice" aria-hidden="true">'
            f'<path d="M-600-30q150-70 300-20t300-20 300 10 300-30V60H-600z" fill="var(--far)"/><g transform="translate(-235 -8)">{palm(0, .9)}</g><g transform="translate(330 -8)">{tree(0, 1)}</g>'
            f'<g transform="translate(-440 -6)">{tree(0, .8)}</g><g transform="translate(94 -6)">{art}</g><path d="M-600-6Q0-22 600-6V60H-600z" fill="var(--ground)"/><path d="M-600 20Q0 4 600 20" stroke="var(--road)" stroke-width="24" fill="none"/>'
            f'<g class="go-by"><g transform="translate(-60 20)">{crowd(5)}<g transform="translate(62 -34) scale(.8)">{LEAD}</g></g></g></svg>')
