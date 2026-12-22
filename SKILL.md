---
name: exams-pyqs-whiteboard-explainers
description: Turn any exam PYQ / MCQ book or PDF (Dental Pulse, NEET MDS / INI-CET / NEET PG / UPSC / JEE question banks...) into solve-along tutorial videos, one part per paper year. 16:9 split screen - LEFT the real book page with a highlighter reading the stem, red X on traps and a red band + ring + tick on the answer; RIGHT a black-marker hand drawing the explanation live on a whiteboard - with a Hinglish teacher think-aloud voice, Roman-Hinglish captions, Q counter, marker SFX and light music. Use when someone asks to "solve my PYQs on video", "make question-by-question videos from this book", or gives this repo's link.
---

# Exams PYQs → whiteboard solve-along videos

> **First contact with this repo ("check this" / a link):** do not summarise the README. Read this file, then
> open with the intake (step 1) as one short message with a likely default for each question.

> **RULE 0: it is the real book, solved live.** The left half is always the user's own page crop (never retyped,
> never redrawn). The right half is always drawn **live by a hand** on the VO words. A board that pops in, or a
> still picture with captions, is a slideshow and fails.
> **RULE 1: raster only.** PNG drawings, keyed marks, photo crops. No SVG anywhere.
> **RULE 2: approval before the long render.** Script + 3 stills + a ~90 s sample first; the full render only
> after the user says yes. Looking at the stills yourself is not approval.
> **RULE 3: no secrets, no credit.** API key and voice id only from env vars. No AI / tool / voice credit on the
> video (screen, captions, VO). End card = the name the user gives.
> **RULE 4: never publish.** Deliver files; the user uploads.

**Engine:** this repo is the format + choreography layer. The render engine (whiteboard paper, photographic
marker hands, draw-on, captions, music, mix, mux, QA gates) is the companion repo
**[video-director-skill](https://github.com/swapagrawal14/video-director-skill)**. Its rules (fresh look,
`finish.py` SHIPPABLE) apply too.

---

## Step 0: setup (once)
```bash
git clone https://github.com/swapagrawal14/video-director-skill ../video-director-skill   # or set VIDEO_DIRECTOR_SKILL
bash ../video-director-skill/scripts/setup.sh        # must end with "Setup done."
pip install -r requirements.txt
export VIDEO_DIRECTOR_SKILL=$(cd ../video-director-skill && pwd)
export CARTESIA_API_KEY=...  CARTESIA_VOICE_ID=...   # the user's; never write them into any file in the repo
```

## Step 1: intake (one message, defaults so a one-word reply works)
1. **The book / PDF and chapter** (photos or PDF pages of the question pages **and** the answer-key page).
2. **Which paper first** (default: the oldest paper in the chapter = Part 1), and the question count.
3. **Voice**: their own Cartesia clone (default if they have one) or a stock voice; language Hinglish (default).
4. **End-card name** exactly as they want it.
5. Length: one video per paper (default), or A/B halves if it runs past ~20-25 min.

## Step 2: script (`script.md`) → user's yes
- `bash scripts/new_part.sh parts/<book>-<subject>-<paper>` scaffolds the folder.
- Read every question and its printed key from the user's pages. Write `script.md` in the format of
  [`docs/SCRIPT_FORMAT.md`](docs/SCRIPT_FORMAT.md): per question LEFT / WB / VO / TRICK, in the fixed order
  **READ → THINK ALOUD → EXPLAIN → TICK (answer + why each trap is wrong) → TRICK**.
- **Fact-check every claim** against a standard textbook. Where the book key is doubtful: VO states the book key,
  then one textbook line (⚠ in the heading, row in the "keys flagged" table).
- Add the runtime estimate (~30 s per recall Q, 45-60 s per concept/image Q) and the "facts to verify" list.
- Voice rules: [`docs/VOICE.md`](docs/VOICE.md).

## Step 3: lines + assets
1. `scenes.json`: split each question's VO into 3-6 lines: `vo` (Devanagari Hindi + English for TTS), `cap`
   (Roman Hinglish, same word count), `action`, `chapter` on the first line, `doubtful` where flagged.
2. `pyq.json`: book header, board title, paper, total_questions, end_card, voice env name, drawings list.
3. `python3 scripts/check_script.py <part> --sample` (for the sample) → **SCRIPT CHECK PASSED**.
4. Book crops: one per question (`book/qNN_raw.png`: stem + all options), the header strip (`book/hdr_raw.png`) and
   the key strip (`book/key_raw.png`), from the user's own photos/PDF. Board drawings: generate each on plain white
   in a clean marker-illustration style (`raw/<name>.png`), plus one sheet of 4 red marker marks in reading order
   (arrow, ring, tick, X → `raw/marks.png`). Then `python3 scripts/prep_assets.py batch <part>`.
   Layout rules: [`docs/LAYOUT.md`](docs/LAYOUT.md).

## Step 4: voice + timing
```bash
python3 scripts/make_project.py <part>                       # -> project.json (fails on vo/cap count mismatch)
python3 scripts/tts_cartesia_ts.py <part>                    # -> vo/sNN.wav + words (cached, never re-bills)
python3 $VIDEO_DIRECTOR_SKILL/scripts/build_timing.py <part> # -> timing.json
python3 $VIDEO_DIRECTOR_SKILL/scripts/words_project.py <part># -> words.json on the final timeline
```
Fix any `COUNT MISMATCH` line and re-run it with `--only N --force`.

## Step 5: choreography (`scenes.py`)
Copy `template/scenes.py`, one block per question. `python3 scripts/render.py <part> times` lists each scene's words.
Every event hangs off a spoken word (`wt(scene, 'word')`), never a typed time:
- LEFT (red hand): `Card` slide-in, `swipe` highlighter while the stem is read, `trap` X on the word naming each
  trap, `answer` band + ring + tick + key-strip ring on "answer".
- RIGHT (black hand): `pic` / `stroke` / `label` draw the explanation on its words; give drawn things a `live`
  action (spin, marching beam, a character that acts); one red accent; trick line in red at the bottom.
- `counter('NN', span)` per question, `end_card(...)` at the end.
Worked example: [`examples/dental-pulse-oral-radiology-aipg2017/scenes.py`](examples/dental-pulse-oral-radiology-aipg2017/scenes.py).

## Step 6: approval pack → STOP for the user's yes
1. `python3 scripts/render.py <part> stills t1 t2 t3` → 3 stills (intro title, mid-explanation, tick moment).
   Look at them yourself first ([`docs/QA.md`](docs/QA.md) gate 1).
2. A ~90 s sample (intro + 2 questions) through the whole chain (step 7) with `finish.py` SHIPPABLE.
3. Send: the script, the 3 stills, the sample, the flagged keys, the runtime estimate, and ask one-video-or-A/B.
   **Wait for the yes.**

## Step 7: full render in batches, then finish
```bash
python3 scripts/render.py <part> batch 01 14      # review 3 frames, then 15 28, then 29 42 ...
bash scripts/pipeline.sh <part> video              # all chunks (cached) -> video_only.mp4
bash scripts/pipeline.sh <part> audio              # sfx events -> marker SFX bed, calm music, mix at -14 LUFS
bash scripts/pipeline.sh <part> captions           # karaoke captions in the board half + chapters + SRT
NAME=<Part1>.mp4 bash scripts/pipeline.sh <part> mux
NAME=<Part1>.mp4 bash scripts/pipeline.sh <part> finish   # must print SHIPPABLE
```
(`pipeline.sh <part> <stage>`; stages: check project voice timing stills video audio captions mux finish.)

## Step 8: deliver
MP4 (passport matches), `chapters.txt`, `captions.srt`, a thumbnail, title + description. Then offer the next
part (next paper year). Never upload. Never commit MP4s, voice clips, keys or book page photos to any repo.

## Do / don't
- Do keep one part per paper; ~14-question batches; the same layout every part (it is a series).
- Do tick the **book's** key; flag doubts with one textbook line.
- Don't retype the book, don't use SVG, don't let anything appear without a hand, don't put captions on the book.
- Don't mention AI/tools anywhere in the output; don't hardcode keys or voice ids.
