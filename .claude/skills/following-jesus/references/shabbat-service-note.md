# Shabbat service note

A message for the whole house, dated by the Hebrew and Gregorian calendars. Priests preach from it, so every line must be true and easy to say aloud.

Read `message-craft.md` first. This page puts those steps in the order of the service.

## Before writing

1. **Date.** Run `python3 <this skill's folder>/scripts/shabbat.py YYYY-MM-DD`. Copy its heading. Never work out a Hebrew date, sequence or quarter from memory.
2. **Plan.** Open the quarter's plan in the Believers Country repo: `content/shabbat-services-YYYY-qN.json`. Keep its title, texts, focus, bread, cup and summons. If there is no plan for that date, ask for the topic.
3. **Old note.** If a note for this Shabbat exists, read it first. Keep its best lines and its movements. Change only what is wrong, unclear or missing.
4. **Words.** Look up every key word with `scripts/scripture.py`. Check who is speaking, to whom and why.
5. **Verses.** Quote the NASB 1995 exactly and check it against a published text. If it cannot be checked, say so and mark it "not checked".

## The note, in order

1. **Heading**: service number, title, Hebrew date, sequence, Gregorian date, quarter and its emphasis
2. **In one sentence**: the whole message, in plain words
3. **Governing text**: the main passage, then its key phrases
4. **Governing thought**: the need people carry in, last Shabbat's point, today's question, the answer. Under 200 words
5. **Where this Shabbat falls**: the month and the quarter's question
6. **The sequence lens**: the letters, under 100 words. Say plainly that this is an observation and proves nothing
7. **Christ and His finished work**: where He stands in this text, and what He has already done. The rest of the note stands on this
8. **Movements**: four to six. Each has one passage and one point, and at least one is a Bible story told slowly, stopping on a detail people pass over. The two or three that carry the message go through all five layers, ending with "How sure is this?". The others are taught simply
9. **The great correction**: the picture people often carry, put kindly, and the picture the verse gives instead
10. **The quarter's question**: three or four honest questions
11. **The Table**: before the Table, at the bread, at the cup
12. **Response**: silence, a reading for leader and people, and an invitation to trust Jesus with a short prayer
13. **The summons**: one thing to do this week, small enough to finish, using what they already have, that helps someone else
14. **Closing confession**: lines that agree with the verses already read
15. **For His glory**: one short paragraph on what this makes us together
16. **For the priest**: a time for each part, adding up to 45 minutes, a place marked `[your story]`, and the word claims to handle with care

Finish with a table of verses and key words, each marked settled, likely or disputed.

## Rules for these notes

- The finished work comes before any instruction.
- The text leads. The date and letters never decide the topic or the doctrine.
- Do not say more than a word can carry. *Naos* is the sanctuary, where *hieron* can mean the whole temple area. It does not always mean the Holy of Holies.
- Where old manuscripts differ, say so in one line.
- No invented people or stories. No promise of wealth or healing on demand. Nobody is told that weak faith caused their pain.
- Plain words, short sentences. A twelve-year-old should follow it when it is read aloud.
- Join each Shabbat to the one before and the one after.

## Saving

- File: `shabbat/YYYY-MM-DD-topic.md` in the private repo, with `title, date, hebrew, sequence, service, quarter, scripture, word, topics, sure` at the top.
- It appears in the Priest Archive under **From Shabbat To Shabbat**, listed by date and by topic.
- Never replace a note already there without asking. The originals in Google Drive are never changed.
- Show a new note first. Save it when it is approved.
