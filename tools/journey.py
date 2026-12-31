"""The two journeys: twelve places in one day, and the days of this year on one road."""
import math
from calendar import month_name

# minutes after 6 PM; latitude, longitude and the way we face; name on the land; is the site known;
# hour in short, title, hour and place, words copied from the KJV, reference, landmark (docs/marks.js draws it)
DAY = [
    (14, 32.881, 35.575, 236, "Capernaum", True, "Sunset", "The whole city came to the door", "At sunset, in Capernaum", "And at even, when the sun did set, they brought unto him all that were diseased.", "Mark 1:32", "door"),
    (135, 31.774, 35.234, 100, "Jerusalem", True, "By night", "He came by night with a question", "By night, in Jerusalem", "Rabbi, we know that thou art a teacher come from God.", "John 3:2", "gate"),
    (245, 32.915, 35.52, 165, "A mountain", False, "All night", "All night with His Father", "Through the night, on a mountain", "He went out into a mountain to pray, and continued all night in prayer to God.", "Luke 6:12", "tree"),
    (360, 41.013, 24.284, 222, "Philippi", True, "Midnight", "They sang at midnight", "At midnight, in Philippi", "And at midnight Paul and Silas prayed, and sang praises unto God: and the prisoners heard them.", "Acts 16:25", "prison"),
    (560, 32.84, 35.585, 206, "Sea of Galilee", True, "Fourth watch", "He came to them on the water", "In the fourth watch, on the Sea of Galilee", "And in the fourth watch of the night Jesus went unto them, walking on the sea.", "Matthew 14:25", "boat"),
    (655, 32.905, 35.555, 96, "A solitary place", False, "Before day", "He rose before the day", "A great while before day, in a solitary place", "He went out, and departed into a solitary place, and there prayed.", "Mark 1:35", "alone"),
    (735, 31.779, 35.229, 76, "The garden", False, "Sunrise", "The tomb was open", "At sunrise, in the garden", "They came unto the sepulchre at the rising of the sun.", "Mark 16:2", "garden"),
    (900, 31.772, 35.229, 128, "Jerusalem", True, "9 am", "The Spirit came", "At the third hour, about 9 am, in Jerusalem", "For these are not drunken, as ye suppose, seeing it is but the third hour of the day.", "Acts 2:15", "upper"),
    (1080, 32.21, 35.285, 250, "Sychar", True, "Noon", "He sat down, tired, by the well", "At the sixth hour, about noon, at Sychar", "Jesus therefore, being wearied with his journey, sat thus on the well.", "John 4:6", "well"),
    (1262, 31.7785, 35.2295, 112, "Golgotha", False, "3 pm", "It is finished", "At the ninth hour, about 3 pm, at Golgotha", "He said, It is finished: and he bowed his head, and gave up the ghost.", "John 19:30", "cross"),
    (1330, 31.838, 35.545, 252, "By the Jordan", False, "4 pm", "Come and see", "At the tenth hour, about 4 pm, by the Jordan", "They came and saw where he dwelt, and abode with him that day.", "John 1:39", "shelter"),
    (1392, 31.84, 35.12, 256, "Emmaus", False, "Evening", "Stay with us", "Toward evening, at Emmaus", "Abide with us: for it is toward evening, and the day is far spent.", "Luke 24:29", "table"),
]

# theme, place, words copied from the KJV, reference. docs/places/01.webp to 12.webp are the pictures, made by tools/scenery/pictures.js; docs/hours/ holds the twelve hours of DAY
YEAR = [
    ("Hearing the Son", "The shore of Galilee", "Follow me, and I will make you fishers of men.", "Matthew 4:19"),
    ("Who Jesus is", "Caesarea Philippi", "Thou art the Christ, the Son of the living God.", "Matthew 16:16"),
    ("The finished work", "Golgotha", "It is finished.", "John 19:30"),
    ("New creation", "The garden", "Jesus saith unto her, Mary.", "John 20:16"),
    ("Children of the Father", "The road home", "His father saw him, and had compassion, and ran.", "Luke 15:20"),
    ("The Holy Spirit", "Jerusalem", "They were all filled with the Holy Ghost.", "Acts 2:4"),
    ("The renewed mind", "The Emmaus road", "Then opened he their understanding.", "Luke 24:45"),
    ("Prayer and ministering to the Lord", "Antioch", "They ministered to the Lord, and fasted.", "Acts 13:2"),
    ("Guidance and obedience", "Troas", "Come over into Macedonia, and help us.", "Acts 16:9"),
    ("Work, money and service", "Corinth", "By their occupation they were tentmakers.", "Acts 18:3"),
    ("Home, church and nation", "Philippi", "Come into my house, and abide there.", "Acts 16:15"),
    ("Endurance and hope", "The City", "The glory of God did lighten it, and the Lamb is the light thereof.", "Revelation 21:23"),
]

THEMES = {1: "Come and see", 2: "I will make you", 3: "Learn of me", 4: "Behold the Lamb", 5: "My Father, and your Father", 6: "Receive ye the Holy Ghost", 7: "Abide in me", 8: "I have called you friends", 9: "Return unto me", 10: "God with us", 11: "So send I you", 12: "Be with me where I am"}  # 2027 walks another road past the same places. A month gets its line here when its days are written


def day_list(esc):
    """Twelve pictures in a row, one day from sunset to evening. The verse is spoken above, when the road gets there."""
    return "".join(f'<li data-m="{m}" data-at="{la},{lo},{way}" data-label="{esc(name)}" data-mark="{mark}"{" data-known" if known else ""} data-when="{esc(when)}" data-v="{esc(q)}" data-r="{r}">'
                   f'<button type="button"><img src="hours/{i:02}.webp" alt="" width="900" height="1000" loading="lazy"><span>{hour}</span><b>{esc(t)}</b><small>{r}</small></button></li>'
                   for i, (m, la, lo, way, name, known, hour, t, when, q, r, mark) in enumerate(DAY, 1))


def road(t):
    """How far across the page the road is, in percent. t runs from 0 to 12 through the year."""
    return 50 - 41 * math.cos(math.pi * t)


def year_road(metas):
    """A light for each day of this year. A day not yet written for it opens the first year's page. The lists in year.html are the way in for keyboards and screen readers."""
    out = ""
    for i, (theme, place, verse, ref) in enumerate(YEAR):
        days = [m["date"] for m in metas if m["date"][-5:].startswith(f"{i + 1:02}")]
        line = "M" + "L".join(f"{road(i + k / 20):.1f} {k * 5}" for k in range(21))
        dots = "".join(f'<a href="d/{d}.html" tabindex="-1" data-k="{d}" title="{int(d[-2:])} {month_name[i + 1]}" style="left:{road(i + (n + .5) / len(days)):.1f}%;top:{(n + .5) / len(days) * 100:.1f}%"></a>'
                       for n, d in enumerate(days))
        out += (f'<section class="month{" back" if i % 2 else ""}"><img src="places/{i + 1:02}.webp" alt="" width="1600" height="1000" loading="lazy">'
                f'<div class="on"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="{line}"/></svg><div class="dots" aria-hidden="true">{dots}</div>'
                f'<div class="what"><h3><a href="year.html#m{i + 1}">{month_name[i + 1]}</a></h3><p>{THEMES.get(i + 1, theme)}</p><p class="at">{place}</p><p class="at"><q>{verse}</q> {ref}</p></div></div></section>')
    return out
