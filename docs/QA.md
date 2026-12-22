# QA: what must pass before anything is shown or delivered

## Gate 0: content (before any voice money is spent)
`python3 scripts/check_script.py <part> [--sample]` must print **SCRIPT CHECK PASSED**:
vo/cap word counts equal, an action on every line, each question reads "Question N" first, says the answer, has a
"Trick" line, doubtful keys state the book key + a textbook line, no tool/AI credit anywhere, end card set,
question count = `total_questions`.

Then a human-level fact check (you, the agent): every number, dose, angle, eponym and "why the trap is wrong" line
against a standard textbook. Keep a "Facts to verify" list at the bottom of script.md and tick it off.
Re-read each answer against the book's printed key: **the video ticks the book key** (flag ⚠ where the book is doubtful).

## Gate 1: stills (the approval sheet)
Render 3 stills (`render.py <part> stills t1 t2 t3`): intro title, a mid-explanation frame, a tick moment.
Look at each one yourself before showing it:
- [ ] book crop sharp, readable, not cut off; highlighter sits under the stem, not over other lines
- [ ] ring / tick / X sit on the right option letters (measure book-crop coords again if off)
- [ ] key-strip ring on the right entry
- [ ] board drawing inside the right half (nothing crosses the divider), labels not overlapping drawings
- [ ] one red accent on the board; counter shows the right `Q NN / total`
- [ ] no text cut mid-word, nothing off-frame, no SVG-looking icons

## Gate 2: the ~90 s sample
Intro + 2 questions, full sound. Watch / listen for:
- [ ] voice natural Hinglish, numbers pronounced right, no English read in a Hindi accent where it hurts meaning
- [ ] captions in the board half only, sweeping on the spoken word, Roman Hinglish, no Devanagari
- [ ] each mark lands **on** its word (±0.2 s), the hand is never idle-drawing during silence
- [ ] marker SFX audible but soft; music under the voice
- [ ] end-card name right; no tool/AI credit anywhere

## Gate 3: video-director-skill gates (every render, sample and full)
```bash
python3 $VIDEO_DIRECTOR_SKILL/scripts/finish.py <part> <part>/<name>.mp4 <part>/captions.ass
```
must print **SHIPPABLE** (lint, anim_plan, motion_qa --check, qa: loudness -14 LUFS, true peak, black/frozen frames,
A/V length, faststart, caption overlap/speed). It writes `<name>.mp4.passport.json`; deliver only a file whose
passport matches (`finish.py --verify`). `render.py <part> plan` writes the `animation_plan.json` it needs.

## Gate 4: batches (full render)
Render in batches of ~14 questions (`render.py <part> batch 01 14`), spot-check 3 frames per batch (a stem read, a
mid-explanation, a tick), then the next batch. Re-render only the broken batch. Finally `render.py <part> all`
(cached chunks are reused) → audio → captions → mux → finish.

## Delivery
MP4 + chapters text (`chapters.txt`) + `captions.srt` + a thumbnail + title/description. **Never upload or publish
for the user.** Never commit the MP4, the voice clips or the book photos to this repo.
