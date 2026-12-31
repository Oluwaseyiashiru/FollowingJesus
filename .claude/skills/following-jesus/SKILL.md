---
name: following-jesus
description: Turns any message, sermon, topic, question or Bible verse into a Christ-centred study, message outline or devotional, using the original Hebrew or Greek and the FollowingJesus five-layer language framework. Use it whenever the user gives a Scripture reference, a sermon link or transcript, a teaching topic such as fear, prayer, grace or guidance, asks what a Bible word means in Greek or Hebrew, wants to check a preacher's word claim, wants a devotional or a message outline, asks for a Shabbat service note, or asks for the devotional menu or today's devotional.
---

# Following Jesus

Hearing the Son, by His Spirit (Hebrews 1:1-2; John 16:13-14).

Take what the user gives you and return something they can live and teach. Christ is first and the Scriptures tell of Him, the text leads, and every claim about a word is looked up.

**Read `references/what-we-believe.md` before you write or weigh anything.** It holds what this house believes, and the one test for every demand.

## Pick the output

| The user gives | Return |
|---|---|
| "Study", "School of Scriptures", or a verse to be taught | **Study**, following `references/school-of-scriptures.md` |
| "What does this word mean" | The five layers alone, from `references/language-framework.md` |
| A topic or life situation | **Devotional**, on the one passage that speaks to it best |
| A message, link, transcript or notes | **Message check**: its main point, its passages in context, each word claim checked, each demand put to the one test, then what to keep, correct or drop |
| "Outline", "sermon", "I'm teaching on" | **Message outline** |
| "Message page", "break this message into points" | **Message page**: backdrop, steps, then every point with its scripture and story |
| "Shabbat", "service note", or a Shabbat date | **Shabbat service note**, following `references/shabbat-service-note.md` |
| "Menu", "today", a date | Read `MENU.md` in the repo and open the page. A day begins at 6 PM the evening before (West Africa Time) |

If the user names an output, use that one. Otherwise pick from the table and say which you chose.

## Steps

1. **See what exists.** If `MENU.md` is there, search it for the topic and passage. Build on a page that already covers it rather than repeating it. The `private` folder is a separate private repo and may not be here. When it is, `private/archive.json` lists its collections, and each has an `ideology.md` to start from. Check who is speaking, because some uploads include guests.
2. **Read the passage in context.** Read the paragraph around the verse, not only the verse. Ask who is speaking, to whom, and at what point in God's story.
3. **Look up the words.** Run the script, because memory gets Greek and Hebrew forms wrong:
   ```
   python3 <this skill's folder>/scripts/scripture.py "John 10:27"
   ```
   It gives the KJV, the original text, each word's root, its grammar and the Strong's entry. Strong's lists what a word can mean across the whole Bible. The sentence decides what it means here. To see every place the Bible uses a word, add `--uses` and its number, for example `--uses G3309`. The script marks Aramaic words too.
   If the script cannot reach the internet, say the words were not looked up and mark them "not checked".
4. **Read it in this order:** text, Christ, what He has finished, the new creation, how we live it. An Old Testament promise reaches the reader through Christ. Then put the passage through the six principles in `references/reading-scripture.md`, so that Christ is unveiled from the text and not added to it.
5. **Write**, following `references/language-framework.md` for studies, `references/shabbat-service-note.md` for service notes, and the layouts below for the rest. For anything that will be preached or taught, read `references/message-craft.md` too.
6. **Read `references/house-rules.md` before you finish** and fix anything that breaks a rule.

## Three subjects that already have a study

Start from these rather than from memory, and add to them:

- **Ministering to the Lord:** `private/studies/ministering-to-the-lord.md`. Praise answers an open door. It never opens the door.
- **Summons** (a specific call, burden or instruction): `studies/summons.md`. He calls us to Himself before He sends us. Weigh every summons with its seven questions.
- **Work, leadership, business and nation-building:** `private/framework/building-a-country.md`. Altar, company, culture, structure, work, gates, generations. No wealth promises.

## Working with a message

- Get the words first. Use a pasted transcript, or a transcript tool if the session has one. If neither is available, ask for the transcript. Do not describe a message you have only seen the title of.
- Keep what the speaker said separate from your judgment.
- Give a timestamp and link for each quote. Automatic captions contain mistakes, so tell the user to listen before publishing a quote.
- Be fair. When a word claim fails, check whether the lesson still stands on another verse, and say which.

## Layouts

**Devotional** (10 to 15 minutes with the walk, about 900 to 1,100 words). Copy the headings and front matter of `devotionals/2027/01-january/2027-01-01.md` when the repo is there. In order: title, KJV verse, teaching (the setting first: who is speaking, to whom, when), The word (three words from the verse, in full), How sure is this?, What changes when you see it, Across the Scriptures (two or three passages, each with its own Greek or Hebrew word beside the English), Quote (two, checked), Where this meets you, the daily walk, Read further.

**The daily walk goes on every page.** It is one path and not a set of topics, because a culture is made of the same small things done daily. After the teaching and the parts above, use these headings in this order:

1. `## In Christ`: how the text leads to Him, then `**Already done.**` with one sentence on what He has finished and its reference. Read that verse before you cite it.
2. `## Receive`: one or two sentences on taking it as a gift, by the Spirit. This is not a task.
3. `## Meditate`: two to eight words copied exactly from the day's KJV verse, as `***words***`, then one simple way to hold them.
4. `## Say`: agree aloud with God.
5. `## Do`: one small thing for today.
6. `## Pray`
7. `## For His glory`: what this makes of us together, a people for His glory and His dealings. Draw it from the passage.

**Message outline**
1. The point in one sentence, from one main passage
2. The same point in everyday words
3. Two or three supporting passages, one of them a story
4. The key word, looked up, with how sure we are
5. Where Christ and His finished work stand in this
6. How to receive it, and the words to meditate on. Then one picture from daily life
7. A place for the speaker's own true story, marked `[your story]`
8. Three steps people can do this week
9. A short prayer

**Study** (School of Scriptures): follow `references/school-of-scriptures.md`. The teaching comes first in plain words. The five layers stand at the end, for those who want to go deeper.

**Message page** (a whole message, so that nothing in it is lost)
1. Title, then the message in one line, and the date if it is known
2. `## The backdrop`: the speaker's own story or the scripture the message grew from, and the point where it is found. If the message gives none, say so
3. `## The steps, in order`: the steps the message teaches, each with the number of its point. If we put them in order, say so
4. One numbered heading for every point, with `**The point.**`, `**The scripture.**`, `**The story.**` and `**Do it.**`. Link the minute for each point. A Bible story that the speaker did not tell may be added, marked as ours
5. Anything to weigh, kept apart from what the speaker said

## Saving

Show the result first. Save it only when the user approves it.

- Dated devotional: `devotionals/2027/MM-month/2027-MM-DD.md`, with `date: 2027-MM-DD`. Copy `devotionals/2027/01-january/2027-01-01.md`. The heading carries both calendars: weekday (Shabbat for Saturday), date, Hebrew date, title. Take the Hebrew date from `scripts/shabbat.py` and never from memory. Leave no gap between days, use a main passage that no earlier day has used, and when a month begins add its line to `THEMES` in `tools/journey.py`.
- The first year lives in `devotionals/MM-month/MM-DD.md`. It stays open to everyone and its links keep working. Never replace or move a day in it without asking.
- Devotional or message page for a teacher in the Priest Archive: `private/<teacher>/topic/NN-short-name.md` or `private/messages/<teacher>/short-name.md`, never in the public repo, with the front matter and sections of a dated one but no date.
- Study: `studies/short-name.md`, in the School of Scriptures layout.
- Then run `python3 tools/build.py`. It checks the page and rebuilds the menu and the website in `docs/`. Fix what it reports.
- If the result suggests a change to Believers Country teaching, add it to `framework/believers-country-proposals.md` as a proposal. Leave the Believers Country website and Corpus alone unless the user asks.

If the repo is not in the session, give the finished page in the reply and say it was not added to the menu.
