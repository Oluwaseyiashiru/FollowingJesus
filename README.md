<a href="https://oluwaseyiashiru.github.io/FollowingJesus/"><img src="docs/cover.webp" alt="Following Jesus. A company of small lights follows one Light over the real hills and lakes of Scripture, past landmarks such as the cross and the garden, as the sky turns from sunset to night, sunrise and day." width="100%"></a>

<h3 align="center"><a href="https://oluwaseyiashiru.github.io/FollowingJesus/">Start the journey</a></h3>

<p align="center">
<a href="https://oluwaseyiashiru.github.io/FollowingJesus/docs/today.html">Today's page</a> &nbsp;&nbsp;
<a href="MENU.md">Find a page</a> &nbsp;&nbsp;
<a href="https://oluwaseyiashiru.github.io/FollowingJesus/docs/studies.html">Studies</a>
</p>

> God... hath in these last days spoken unto us by his Son. *(Hebrews 1:1-2)*

He said "Follow me", and people got up and walked. This is a road for doing the same: 366 daily pages, from the shore of Galilee to the City He lights.

We want to become a people for His glory and a people for His dealings. That is why this work says "country". By extension it is what we mean by kingdom: a King, with a people who are glad to live under Him. [Read why we say country](framework/a-people-for-his-glory.md).

## Two journeys

**One day, round the clock.** Our day starts at 6 PM, so the road starts at sunset. It passes twelve moments in Scripture, most of them at the hour the Bible gives.

| Evening | Night | Morning | Day |
|---|---|---|---|
| Sunset, the door at Capernaum | Midnight, singing in Philippi | Before dawn, He prays alone | Noon, the well at Sychar |
| By night, Nicodemus | Fourth watch, He walks on the sea | Sunrise, the open tomb | 3 PM, the cross |
| All night, He prays | | 9 AM, the Spirit comes | 4 PM "Come and see", then Emmaus |

**One year, one road.** Each month passes a place.

| Month | Place | Theme | Month | Place | Theme |
|---|---|---|---|---|---|
| January | The shore of Galilee | Hearing the Son | July | The Emmaus road | The renewed mind |
| February | Caesarea Philippi | Who Jesus is | August | Antioch | Prayer and ministering to the Lord |
| March | Golgotha | The finished work | September | Troas | Guidance and obedience |
| April | The garden | New creation | October | Corinth | Work, money and service |
| May | The road home | Children of the Father | November | Philippi | Home, church and nation |
| June | Jerusalem | The Holy Spirit | December | The City | Endurance and hope |

There are 366 pages, with one for 29 February. Days 7, 14, 21 and 28 of each month are full five-layer studies.

## The daily walk
Every page takes the same path, until it becomes a culture (Deuteronomy 6:7):

| Evening | As you lie down | As you rise | On the way | At the table |
|---|---|---|---|---|
| **In Christ**, what He has already done. Then **receive** | **Meditate** | **Say** | **Do**, and **pray** through the day | **For His glory**, what it makes of us together |

## Use the skill
Open this repo in Claude Code and type:

```
/following-jesus fear of the future
/following-jesus Romans 8:26
/following-jesus outline: waiting on God
/following-jesus weigh this summons: <what you sense the Lord is saying>
/following-jesus <paste a message or transcript>
```

You see the result first. When you approve it, it is saved and the menu updates.

## What is where
- `devotionals/` the daily pages
- `docs/app.webmanifest`, `docs/sw.js` make the site an app that opens without internet. The build writes the list of saved pages, `docs/files.js`
- `studies/` word studies and claim checks. `studies/full/` holds the long ones (Follow Me, Meditate, Mercy, Tongues), in NASB 1995. Their verses and words are in `docs/s/*.json`
- `docs/archive.html` the Priest Archive: the studies and frameworks, locked with a code. Their text is in a private repo. `tools/archive.py` says how to rebuild it
- `framework/` the vision and the frameworks
- `docs/` the website. It is built from the pages, so edit the pages and not the HTML
- `tools/scenery/` makes the land and the month pictures from open height measurements. The hills are drawn about twice their real height
- `sources/` where the texts and quotes come from
- `.claude/skills/following-jesus/` the skill, your language framework and the house rules

After editing any page, run `python3 tools/build.py`. It checks the verse, the original words and the sections, then rebuilds the menu and the website.

## Please note
This is personal study material. It is independent and is not endorsed by Pastor Poju Oyemade, The Covenant Nation, Joseph Prince, New Creation Church, Pastor Chris Oyakhilome, Loveworld, Christ Embassy, Pastor Sam Adeyemi, Daystar Christian Centre or any writer quoted. It is not for sale.
