"""The yellow and black page for a long study of one teacher. Its look is in docs/study.css. Shown inside the Priest Archive. Called by archive.py."""
import csv
import html
import re

SHORT = {"The one idea behind everything": None, "His core ideas": "Ideas", "Nine claims checked": "Word checks",
         "How to use this": "How to use", "Where to listen, by topic": "Where to listen", "Sources and limits": "Sources"}


def page(render, name, text, pages, videos):
    """pages is [(topic, front matter, body)], videos an open csv file with title, channel, length, note and link."""
    title, *parts = re.split(r"(?m)^## ", text)
    title, note = title.removeprefix("# ").split("\n", 1)
    secs = [p.split("\n", 1) for p in parts]
    idea, steps = secs[0][1].strip().split("\n\n", 1)
    flow = "".join(f"<li><b>{a}</b>{b}</li>" for a, b in re.findall(r"\d\. \*\*(.+?)\.\*\* (.+)", steps))
    # On a phone each table row stacks, and study.js labels its cells.
    tell = lambda s: render(s).replace("<table>", '<table class="stack">')
    last, foot = secs[-1][1].strip().rsplit("\n\n", 1)
    secs[-1][1] = last
    nav, body = "", ""
    for head, s in secs[1:]:
        at = re.sub(r"\W+", "-", head.lower()).strip("-")
        nav += f'<a href="#{at}">{SHORT.get(head, head)}</a>'
        days = "".join(
            f'<details><summary><b>{html.escape(m["title"])}</b><span>{m["scripture"]}</span></summary><div class="day" id="{m["date"]}">'
            + tell(re.sub(r"\A\s*# .+\n", "", b).replace("## ", "#### ")) + f'<button type="button" data-copy="{m["date"]}">Copy this devotional</button></div></details>'
            for t, m, b in pages if t == head)
        body += f'<section id="{at}"><h2>{head}</h2>{tell(s)}{"<h3>Devotionals</h3>" + days if days else ""}'
        if head == secs[-1][0]:
            rows = list(csv.DictReader(videos))
            body += f"<details><summary><b>All {len(rows):,} videos</b><span>Title, channel and length</span></summary><ul>" + "".join(
                f'<li><a href="{r["link"]}">{html.escape(r["title"])}</a> <small>{html.escape(", ".join(filter(None, (r["channel"], r["length"], r["note"]))))}</small></li>' for r in rows) + "</ul></details>"
        body += "</section>\n"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta property="og:title" content="{html.escape(title)}">
<title>{html.escape(title)}</title>
<link rel="icon" href="icon.svg">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&amp;display=swap">
<link rel="stylesheet" href="study.css">
<script src="study.js" defer></script>
</head>
<body>
<header><p class="home"><a href="archive.html#" target="_parent">Priest Archive</a> / {name}</p><h1>{title}</h1>{render(idea)}{render(note)}</header>
<ol class="flow">{flow}</ol>
<nav aria-label="Sections">{nav}</nav>
<main>
{body}</main>
<footer>{render(foot)}</footer>
</body>
</html>
"""
