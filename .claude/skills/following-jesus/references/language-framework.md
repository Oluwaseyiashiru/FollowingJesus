# Original-Language Scripture Framework (Master Specification)

## Purpose
This framework provides a repeatable, transparent structure for presenting Scripture alongside its original source language—whether **Hebrew/Aramaic** (Old Testament) or **Koine Greek** (New Testament). Its core goal is to lift key words out of conventional English phrasing so the reader sees what the original text *actually holds*, rather than what English tradition or modern usage has implied.

---

## The 5-Layer Architecture

### Layer 1: Anchor Reference & Familiar Rendering
* **Goal:** Ground the reader in what they already recognize before examining the source text.
* **Elements:** Book, chapter, verse, source language tag, and standard English translation.
* **Rule:** Highlight or bold the specific English word(s) whose conventional translation narrows, softens, or alters the original nuance.

### Layer 2: Original Language Text
* **Goal:** Return to the primary source so the reader sees the exact word the author chose.
* **Elements:**
  * **Old Testament:** Biblical Hebrew or Aramaic script + phonetic transliteration.
  * **New Testament:** Koine Greek script + phonetic transliteration.
* **Rule:** Visually tie the target term in the original script to the highlighted English word in Layer 1.

### Layer 3: Literal Word-for-Word Rendering
* **Goal:** Strip away interpretive smoothing so the reader sees the raw syntax and phrasing directly from the source language.
* **Elements:** A strict, unpolished English rendering mapped directly to the original word order.
* **Rule:** Preserve the literal tension and structure of the original wording; avoid paraphrasing for smooth reading.

### Layer 4: Lexical Disambiguation ("What the Word Actually Holds")
* **Goal:** Explain *why* a single English word cannot carry the full semantic weight of the original term.
* **Elements (per key word):**
  * **Word & Root:** Exact inflected form in the verse + dictionary root form (lemma) in original script.
  * **Conventional Rendering:** What English readers usually see or hear (and any implied bias).
  * **Semantic Range:** Plain-English meanings, imagery, and cultural nuance lost in translation.
  * **Why It Matters:** 1–2 concise sentences explaining how the meaning shifts once restored.

* **How sure is this?** *(added December 2026)* One line after the key words, using one of three levels:
  * **Settled:** lexicons and translations agree.
  * **Likely:** well supported, with some open points. Name them.
  * **Disputed:** scholars read it differently. Give both readings.

* **How it is used:** *(added)* One line per key word: how many times the Bible uses it, and two or three other verses that show what it does in a sentence. Get this from `scripture.py --uses`. Usage decides the meaning. The root only shows where the word came from.

### Layer 5: Reframed Takeaway
* **Goal:** Close the loop between assumption and clarity.
* **Elements:** A direct side-by-side contrast:
  * **Conventional reading:** What it often sounds like at a glance in English.
  * **Original-language reading:** What the verse clearly shows in its source language.

---

## Every scripture, not only the main one *(added December 2026)*
No scripture stands in English alone. The main verse goes through all five layers. Every supporting scripture shows its key Greek or Hebrew word beside it, with how it sounds and what it means. In the repo, write the draft with the marks explained in `tools/original.py`, which fills in the words from the text itself. The build then opens every verse named in the study in its original language, and it stops if a word is not in the verse beside it.

---

## Reusable Template (Copy & Paste)

```markdown
## [Book] [Chapter]:[Verse] ([Language: Hebrew | Aramaic | Greek])

### 1. Standard English Translation
> "[Paste standard English verse, **bolding** the key word(s) to examine.]"

### 2. Original Text
> [Original Hebrew, Aramaic, or Greek text]  
> *Transliteration:* [Phonetic transliteration]

### 3. Word-for-Word Literal Translation
> [Strict literal English rendering matching the original word order]

### 4. Key Meanings in [Hebrew / Aramaic / Greek]
* **`[Transliterated Word]`** (root: *`[lemma]`* — `[Original Script]`)
  * **Usually translated as:** `[Standard English word]`
  * **Also means / carries the sense of:** `[Full plain-English range and imagery]`
  * **How it is used:** [count, and two or three other verses that show the sense]
  * **Why it matters:** [1–2 sentences contrasting the implied English tone with the original intent.]

**How sure is this?** [Settled | Likely | Disputed, with the reason in one line]

### 5. What Changes When You See It
* **Conventional reading:** [How it often sounds at a glance]
* **Original-language reading:** [What the verse clearly shows]
```

---

## Aramaic

* **Old Testament passages in Aramaic:** Genesis 31:47 (two words, Laban's name for the heap), Jeremiah 10:11, Daniel 2:4b to 7:28, Ezra 4:8 to 6:18, and Ezra 7:12-26. The script labels these words ARAMAIC. Tag the study "Aramaic".
* **Aramaic words inside the Greek New Testament:** *Talitha koum* (Mark 5:41), *Ephphatha* (Mark 7:34), *Abba* (Mark 14:36; Romans 8:15; Galatians 4:6), *Eloi, lema sabachthani* (Mark 15:34), *Marana tha* (1 Corinthians 16:22), *Rabbouni* (John 20:16), *mamōnas* (Matthew 6:24). Tag the study "Greek, with an Aramaic word" and lead with the Bible's own translation, where it gives one.
* **Everything else in the New Testament is Greek.** Jesus very likely taught in Aramaic, but the words we have are the Greek ones. The Peshitta is a later Syriac translation. Do not present it, or a guess at "what Jesus said in Aramaic", as the original text.
* **Do not add Aramaic to a message that has none.** If the user wants all three languages, choose supporting verses that really are in each language, such as Daniel 2:20-22 for wisdom or Daniel 3:17-18 for trust.

---

## Reference Example 1: New Testament (Greek)

## John 15:2 (Greek)

### 1. Standard English Translation
> "Every branch in me that does not bear fruit, He **takes away**; and every branch that bears fruit, He **prunes**."

### 2. Original Text
> πᾶν κλῆμα ἐν ἐμοὶ μὴ φέρον καρπὸν **αἴρει** αὐτό, καὶ πᾶν τὸ καρπὸν φέρον **καθαίρει** αὐτό.  
> *Transliteration:* *Pan klēma en emoi mē pheron karpon **airei** auto, kai pan to karpon pheron **kathairei** auto.*

### 3. Word-for-Word Literal Translation
> *Every branch in me not bearing fruit **He-lifts / takes-away** it; and every [one] the fruit bearing **He-cleans** it.*

### 4. Key Meanings in Greek
* **`airei`** (root: *`airō`* — αἴρω)
  * **Usually translated as:** *takes away*
  * **Also means / carries the sense of:** *to lift up, to raise, to carry upward.*
  * **Why it matters:** In vineyard imagery, a fallen branch in the dirt gets no sunlight and cannot bear fruit. The vinedresser lifts it up onto the trellis rather than immediately discarding it.
* **`kathairei`** (root: *`kathairō`* — καθαίρω)
  * **Usually translated as:** *prunes*
  * **Also means / carries the sense of:** *to clean, to cleanse, to clear away what hinders growth.*
  * **Why it matters:** It is an act of care performed on branches that are *already* bearing fruit, not punishment for being dead.

**How sure is this?** Disputed. *Airō* can mean lift up, and it often means take away. Verse 6 speaks of branches thrown out and burned, which supports "takes away". Teach "lifts up" as a possible reading, not as the only one. *Kathairō* as "clean" is settled, and verse 3 repeats the idea.

### 5. What Changes When You See It
* **Conventional reading:** Sounds like a threat of rejection during a dry or barren season.
* **Original-language reading:** Reveals the attentive care of a gardener who lifts up struggling branches and cleans thriving ones for greater growth.

---

## Reference Example 2: Old Testament (Hebrew)

## Psalm 23:1 (Hebrew)

### 1. Standard English Translation
> "The LORD is my **shepherd**; I shall not **want**."

### 2. Original Text
> יְהוָה **רֹעִי** לֹא **אֶחְסָר**  
> *Transliteration:* *YHWH **ro'i**, lo **echsar**.*

### 3. Word-for-Word Literal Translation
> *YHWH [is] my-feeding/tending-one; not I-shall-lack.*

### 4. Key Meanings in Hebrew
* **`ro'i`** (root: *`ra'ah`* — רָעָה)
  * **Usually translated as:** *shepherd*
  * **Also means / carries the sense of:** *to pasture, feed, tend, graze, act as a companion.*
  * **Why it matters:** It is an active participle—not a static job title, but an ongoing action of feeding and tending.
* **`echsar`** (root: *`chaser`* — חָסֵר)
  * **Usually translated as:** *want*
  * **Also means / carries the sense of:** *to lack, be deficient, run short of what is necessary.*
  * **Why it matters:** Modern English hears "want" as *desire*. Hebrew expresses *deficit*—pointing to sufficiency and care rather than getting every wish.

**How sure is this?** Settled on "lack" for *chaser*. For *ro'i*, feeding and tending are settled. "Companion" belongs to a different use of the same letters, so do not build on it here.

### 5. What Changes When You See It
* **Conventional reading:** Sounds like a promise that you will never desire anything else.
* **Original-language reading:** Shows an ongoing relationship with a provider who keeps you from running short of what you truly need.