# Script format

Two files carry the words of a part:

1. **`script.md`**: the human-readable script the user approves (one block per question: LEFT / WB / VO / TRICK).
2. **`scenes.json`**: the same VO split into spoken lines, each with its TTS text, caption text and on-screen action.
   `make_project.py` turns it into `project.json`.

Write `script.md` first, get the yes, then derive `scenes.json` from it.

## One part = one paper
Part 1 = the first paper/year in the book's chapter (e.g. AIPG 2017), Part 2 = the next (2017-18), and so on.
Never mix two papers in one part. Budget **~30 s per recall question, 45-60 s for a concept / image question**
(42 questions ≈ 22 min). If a part runs past ~20-25 min, offer to split it into **A / B** halves (e.g. Q1-21, Q22-41).

## The order inside every question (never skip a beat)
1. **READ**: "Question N." + the stem, short. Highlighter reads it on the book.
2. **THINK ALOUD**: one line on what the options have in common / what the real question is
   ("chaaron options mein 6 feet same hai, toh asli khel angle ka hai").
3. **EXPLAIN** on the board: why the right answer is right, drawn live.
4. **TICK**: "Answer B" (band + ring + tick + key-strip ring), and **why each trap is wrong**, one line each, with a
   red X as each is named.
5. **TRICK**: one desi memory line, spoken and hand-lettered in red ("Brems, yaani BRAKE maaro, X-ray niklo!").

## Doubtful book keys (⚠)
When the book's key disagrees with standard textbooks: **state the book key first, then one textbook line**, and
move on. Never silently "correct" the book, never rant.
> "Book key B deti hai, short film-source distance. Textbook (White & Pharoah) ke hisaab se fog ka main reason unsafe
> safelight ya purani film hai, toh exam mein book key yaad rakho, concept textbook wala."

Mark the heading `· KEY B ⚠` in script.md, list it in the "keys flagged" table, and set `"doubtful": true` on that
question's first line in scenes.json (`check_script.py` then insists the VO says "book" and gives a textbook line).
Fact-check **every** claim (numbers, doses, angles, eponyms) against a standard textbook before the voice is made.

## script.md per-question template
```markdown
## Q7 · <stem, short> · KEY A            (add ⚠ if the book key is doubtful)
**LEFT:** highlighter on "<stem words>"; <traps> get a red X; a) gets band + ring + tick; key strip ringed.
**WB:** <what the hand draws, in the order the VO needs it>.
**VO:** <think-aloud explanation in Roman Hinglish: clue → why right → why each trap wrong>. Answer A.
**TRICK:** "<one desi line>"
```
A full worked script (42 questions, intro, outro, runtime estimate, flagged keys, facts to verify):
[`examples/dental-pulse-oral-radiology-aipg2017/script.md`](../examples/dental-pulse-oral-radiology-aipg2017/script.md).

## scenes.json per-line format
```json
[
 {"q": "02", "chapter": "Q2 Bremsstrahlung",
  "vo":  "Question two. What is bremsstrahlung radiation? चारों options physics के processes हैं, पर brems सिर्फ एक है।",
  "cap": "Question 2. What is bremsstrahlung radiation? Chaaron options physics ke processes hain, par brems sirf ek hai.",
  "action": "Q2 book crop slides in; yellow highlighter swipes under the stem as it is read; hand writes 'Q2' on the board"},
 {"q": "02",
  "vo":  "तो answer B: decelerated या braked electrons. Option A, shell jumping, वो characteristic radiation है।",
  "cap": "To answer B: decelerated ya braked electrons. Option A, shell jumping, woh characteristic radiation hai.",
  "action": "Red ring + tick on option b in the book; red X strikes option a as it is named"},
 {"q": "02", "vo": "Trick याद रखो: Brems, यानी brake मारो, X-ray निकलो!",
  "cap": "Trick yaad rakho: Brems, yaani BRAKE maaro, X-ray niklo!",
  "action": "Trick line hand-lettered in red under the electron"}
]
```
Fields:
- `q`: `"intro"`, `"01"`…`"42"`, `"40A"`, `"outro"`. All lines of one question share it (counter, batches, chapters).
- `vo`: what the TTS reads. Hindi words in **Devanagari**, English terms in **Latin**, numbers as the teacher would
  say them where it matters ("twenty-seventeen", "ninety से one-thirty-five"). See [VOICE.md](VOICE.md).
- `cap`: the Roman-Hinglish caption, **token for token** with `vo` (same word count: the TTS word timestamps are
  mapped 1:1 onto these words). Digits are fine here ("90 se 135").
- `action`: what both hands do on this line (required; it is also the animation plan's shot description).
- `chapter` (optional): on each question's first line, "Q7 <topic>": becomes a YouTube chapter.
- `doubtful` (optional, true): this question's book key is flagged ⚠.
- `lead` / `hold` (optional seconds): breathing room before / after the line (defaults 0.35 / 0.4).

Split a question into **3-6 lines** at natural beats (read, explain, explain, tick, trick) so the choreography can
hang off each line's words.
