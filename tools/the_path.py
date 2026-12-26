"""The Path of Jesus: every main place the Gospels take us, in order, then where He is now and His coming again. A stop opens once path/NN-name.md is written."""
import math

# place: lat, lon, which side its name stands on (b is left and below), how sure we are of the spot
PLACES = {
    "Bethlehem": (31.705, 35.202, "l", ""), "Jerusalem": (31.778, 35.235, "l", ""), "Nazareth": (32.702, 35.298, "l", ""),
    "The Jordan": (31.837, 35.550, "r", "likely"), "The wilderness": (31.60, 35.36, "r", "area only"), "Cana": (32.822, 35.303, "l", "likely"),
    "Capernaum": (32.881, 35.575, "l", ""), "Sychar": (32.213, 35.285, "l", "likely"), "Nain": (32.631, 35.350, "l", ""),
    "The far shore": (32.80, 35.655, "r", "debated"), "Bethsaida": (32.910, 35.631, "r", "likely"), "Magdala": (32.825, 35.515, "b", ""),
    "Tyre": (33.270, 35.203, "l", ""), "Decapolis": (32.62, 35.78, "b", "area only"), "Caesarea Philippi": (33.248, 35.694, "l", ""),
    "The high mountain": (33.392, 35.83, "l", "debated"), "Ephraim": (31.953, 35.300, "l", "likely"), "Jericho": (31.871, 35.444, "l", ""),
    "Emmaus": (31.839, 34.989, "l", "debated"), "Samaria": (32.40, 35.25, "l", "area only"),
}
# part: (what happened, where it happened, place on the map, passage)
STOPS = {
    "He comes": [
        ("The Word made flesh", "Bethlehem", "Bethlehem", "Luke 2:1-20"),
        ("Held by Simeon", "The temple, Jerusalem", "Jerusalem", "Luke 2:22-38"),
        ("The wise men", "The house, Bethlehem", "Bethlehem", "Matthew 2:1-12"),
        ("Carried by night", "Egypt", "", "Matthew 2:13-18"),
        ("The hidden years", "Nazareth", "Nazareth", "Matthew 2:19-23"),
        ("About His Father’s business", "The temple, Jerusalem", "Jerusalem", "Luke 2:41-52"),
    ],
    "He begins": [
        ("The heavens open", "The river Jordan", "The Jordan", "Matthew 3:13-17"),
        ("It is written", "The wilderness", "The wilderness", "Matthew 4:1-11"),
        ("Come and see", "Beyond Jordan", "The Jordan", "John 1:35-51"),
        ("Water into wine", "Cana", "Cana", "John 2:1-11"),
        ("The house of prayer", "The temple, Jerusalem", "Jerusalem", "John 2:13-25"),
        ("Born again", "By night, Jerusalem", "Jerusalem", "John 3:1-21"),
        ("Living water", "Jacob’s well, Sychar", "Sychar", "John 4:1-42"),
        ("Thy son liveth", "Cana", "Cana", "John 4:46-54"),
    ],
    "Galilee": [
        ("This day is this scripture fulfilled", "The synagogue, Nazareth", "Nazareth", "Luke 4:16-30"),
        ("Follow me", "The shore of Galilee", "Capernaum", "Matthew 4:18-22"),
        ("With authority", "The synagogue, Capernaum", "Capernaum", "Mark 1:21-34"),
        ("A solitary place", "Outside Capernaum", "Capernaum", "Mark 1:35-39"),
        ("I will; be thou clean", "A town in Galilee", "Capernaum", "Luke 5:12-16"),
        ("Thy sins be forgiven thee", "The house, Capernaum", "Capernaum", "Mark 2:1-17"),
        ("Wilt thou be made whole?", "The pool of Bethesda, Jerusalem", "Jerusalem", "John 5:1-47"),
        ("Lord of the sabbath", "The fields and the synagogue", "Capernaum", "Mark 2:23-3:6"),
        ("All night in prayer", "A mountain in Galilee", "Capernaum", "Luke 6:12-16"),
        ("The sermon", "The mount", "Capernaum", "Matthew 5:1-7:29"),
        ("Say in a word", "Capernaum", "Capernaum", "Luke 7:1-10"),
        ("Weep not", "The gate of Nain", "Nain", "Luke 7:11-17"),
        ("She loved much", "Simon’s table. Luke does not name the town", "", "Luke 7:36-50"),
        ("The sower", "A boat by the shore", "Capernaum", "Matthew 13:1-52"),
        ("Peace, be still", "The Sea of Galilee", "Capernaum", "Mark 4:35-41"),
        ("In his right mind", "The far shore", "The far shore", "Mark 5:1-20"),
        ("Only believe", "The house of Jairus, Capernaum", "Capernaum", "Mark 5:21-43"),
        ("Without honour at home", "Nazareth", "Nazareth", "Mark 6:1-6"),
        ("Five loaves", "Near Bethsaida", "Bethsaida", "Luke 9:10-17"),
        ("Walking on the sea", "The Sea of Galilee", "Capernaum", "Matthew 14:22-36"),
        ("The bread of life", "The synagogue, Capernaum", "Capernaum", "John 6:22-71"),
    ],
    "Beyond the borders": [
        ("The children’s bread", "Tyre", "Tyre", "Mark 7:24-30"),
        ("Be opened", "Decapolis", "Decapolis", "Mark 7:31-8:9"),
        ("The signs of the times", "Magdala", "Magdala", "Matthew 15:39-16:4"),
        ("Men as trees", "Bethsaida", "Bethsaida", "Mark 8:22-26"),
        ("Whom say ye that I am?", "Caesarea Philippi", "Caesarea Philippi", "Matthew 16:13-28"),
        ("His face shone", "A high mountain", "The high mountain", "Matthew 17:1-9"),
        ("Help thou mine unbelief", "The foot of the mountain", "The high mountain", "Mark 9:14-29"),
        ("A child in the middle", "Capernaum", "Capernaum", "Matthew 17:24-18:35"),
    ],
    "The road to Jerusalem": [
        ("The village that said no", "Samaria", "Samaria", "Luke 9:51-62"),
        ("If any man thirst", "The feast of tabernacles, Jerusalem", "Jerusalem", "John 7:10-8:59"),
        ("I was blind, now I see", "The pool of Siloam, Jerusalem", "Jerusalem", "John 9:1-10:21"),
        ("One thing is needful", "Martha’s house, Bethany", "Jerusalem", "Luke 10:38-42"),
        ("My sheep hear my voice", "Solomon’s porch, Jerusalem", "Jerusalem", "John 10:22-39"),
        ("Where John first baptised", "Beyond Jordan", "The Jordan", "John 10:40-42"),
        ("Lazarus, come forth", "The tomb, Bethany", "Jerusalem", "John 11:1-46"),
        ("A quiet town", "Ephraim", "Ephraim", "John 11:54"),
        ("Where are the nine?", "The border of Samaria and Galilee", "Samaria", "Luke 17:11-19"),
        ("Come down, Zacchaeus", "Jericho", "Jericho", "Luke 18:35-19:10"),
    ],
    "The last week": [
        ("The house filled with fragrance", "Bethany", "Jerusalem", "John 12:1-8"),
        ("He wept over the city", "The Mount of Olives", "Jerusalem", "Luke 19:28-44"),
        ("The fig tree and the tables", "The temple", "Jerusalem", "Mark 11:12-25"),
        ("Questions in the temple", "The temple", "Jerusalem", "Matthew 21:23-23:39"),
        ("Watch", "The Mount of Olives", "Jerusalem", "Matthew 24:1-25:46"),
        ("He washed their feet", "The upper room", "Jerusalem", "John 13:1-17:26"),
        ("Not as I will", "Gethsemane", "Jerusalem", "Matthew 26:36-56"),
        ("The Lord turned and looked", "The high priest’s house", "Jerusalem", "Luke 22:54-71"),
        ("What is truth?", "Before Pilate and Herod", "Jerusalem", "John 18:28-19:16"),
        ("It is finished", "Golgotha", "Jerusalem", "John 19:17-37"),
        ("Laid in a new tomb", "The garden", "Jerusalem", "John 19:38-42"),
    ],
    "He is risen": [
        ("Mary", "The garden", "Jerusalem", "John 20:1-18"),
        ("Our hearts burned", "The road to Emmaus", "Emmaus", "Luke 24:13-35"),
        ("Peace be unto you", "The room with shut doors, Jerusalem", "Jerusalem", "John 20:19-29"),
        ("Lovest thou me?", "The Sea of Galilee", "Capernaum", "John 21:1-25"),
        ("Go ye", "A mountain in Galilee", "Capernaum", "Matthew 28:16-20"),
        ("Taken up", "The Mount of Olives", "Jerusalem", "Acts 1:1-12"),
    ],
    "He reigns now": [
        ("He sat down", "At the right hand of God", "", "Hebrews 10:11-14"),
        ("He ever liveth", "Before the Father, for you", "", "Hebrews 7:23-28"),
        ("He stood for Stephen", "The heavens opened over Jerusalem", "Jerusalem", "Acts 7:54-60"),
        ("Among the candlesticks", "In the middle of His churches", "", "Revelation 1:9-20"),
        ("At the door", "Outside the door of Laodicea", "", "Revelation 3:14-22"),
    ],
    "He comes again": [
        ("I will come again", "Promised on the Mount of Olives", "Jerusalem", "John 14:1-6"),
        ("With a shout", "In the clouds", "", "1 Thessalonians 4:13-18"),
        ("We shall be changed", "In our own bodies", "", "1 Corinthians 15:50-58"),
        ("Every eye shall see Him", "The Mount of Olives", "Jerusalem", "Revelation 1:7"),
        ("The marriage of the Lamb", "At the wedding table", "", "Revelation 19:6-9"),
        ("King of kings", "Heaven opened", "", "Revelation 19:11-16"),
        ("The throne of His glory", "Before all nations", "", "Matthew 25:31-46"),
        ("All things new", "The new Jerusalem", "", "Revelation 21:1-22:5"),
        ("Come, Lord Jesus", "On His way, and here with you", "", "Revelation 22:12-21"),
    ],
}
ALL = [s for part in STOPS.values() for s in part]
W, E, S, N = 34.55, 36.0, 31.35, 33.45  # the piece of land in docs/path/land.webp
mercator = lambda lat: math.asinh(math.tan(math.radians(lat)))
WIDE = 600
HIGH = round(WIDE * (mercator(N) - mercator(S)) / math.radians(E - W))


def spot(place):
    lat, lon, *_ = PLACES[place]
    return round((lon - W) / (E - W) * WIDE), round((mercator(N) - mercator(lat)) / (mercator(N) - mercator(S)) * HIGH)


def land(here=None, up=""):
    """The map. here is the number of the stop that is lit, and the road is lit up to it."""
    walked = [(n, spot(s[2])) for n, s in enumerate(ALL, 1) if s[2]]
    line = lambda pts: " ".join(f"{x},{y}" for _, (x, y) in pts)
    first = {}
    for n, s in enumerate(ALL, 1):
        if s[2]:
            first.setdefault(s[2], n)
    dots = ""
    for place, n in first.items():
        (x, y), side = spot(place), PLACES[place][2]
        lit = here and ALL[here - 1][2] == place
        dots += (f'<a href="{up}path.html#s{n}"{" class=here" if lit else ""}><circle class="tap" cx="{x}" cy="{y}" r="24"/><circle cx="{x}" cy="{y}" r="{9 if lit else 5}"/>'
                 f'<text x="{x + (13 if side == "r" else -13)}" y="{y + (22 if side == "b" else 6)}"{"" if side == "r" else " text-anchor=end"}>{place}</text></a>')
    lit = f'<polyline class="lit" points="{line([w for w in walked if w[0] <= here])}"/>' if here else ""
    return (f'<svg class="land" viewBox="0 0 {WIDE} {HIGH}" role="group" aria-label="Map of the places on the path"><image href="{up}path/land.webp" width="{WIDE}" height="{HIGH}"/>'
            f'<polyline points="{line(walked)}"/>{lit}{dots}</svg>')


def the_list(written):
    told, n = "", 0
    for part, stops in STOPS.items():
        rows = ""
        for title, where, _, ref in stops:
            n += 1
            words = f"<b>{title}</b><span>{where}. {ref}</span>"
            rows += f'<li id="s{n}" value="{n}">' + (f'<a href="path/{written[n]}.html">{words}</a>' if n in written else f"<div>{words}</div>") + "</li>"
        told += f"<section><h2>{part}</h2><ol>{rows}</ol></section>"
    return told


for *_, place, ref in ALL:
    assert not place or place in PLACES, place
