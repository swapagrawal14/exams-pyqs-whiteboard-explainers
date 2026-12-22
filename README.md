# Exams PYQs → Whiteboard Explainers

Turn any exam **PYQ / MCQ book or PDF** into **solve-along tutorial videos**, one part per paper year:
the real book page on the left, a teacher's marker hand explaining live on a whiteboard on the right,
in a Hinglish think-aloud voice.

Give this repo's link to any AI coding agent (Claude Code, Codex, Gemini CLI, Cursor...) and it learns the whole
format from [`SKILL.md`](SKILL.md): intake → script → voice → choreography → stills + sample for approval →
batched full render → QA gates.

![Intro title](examples/dental-pulse-oral-radiology-aipg2017/storyboard/01_intro_title.jpg)
![Mid explanation](examples/dental-pulse-oral-radiology-aipg2017/storyboard/02_mid_explanation.jpg)
![Tick moment](examples/dental-pulse-oral-radiology-aipg2017/storyboard/03_tick_moment.jpg)

*Dental Pulse Vol-3 · Oral Radiology PYQs, Part 1 (AIPG 2017): intro, Q2 Bremsstrahlung mid-explanation, Q3 tick moment.*

## The format
| | |
|---|---|
| Frame | 16:9, 1920×1080, 24 fps, locked split screen |
| **LEFT** | your real book-page crop for one question; a yellow highlighter reads the stem; red **X** on each trap as it is busted; red **band + ring + tick** on the answer; the page's answer-key strip ringed too |
| **RIGHT** | a black-marker hand **draws the explanation live** (diagrams, labels, small acting characters), one red accent, the desi trick line in red |
| Captions | Roman Hinglish, karaoke sweep, bottom of the board half (the book stays clean) |
| Extras | `Q 02 / 42` tape counter, marker SFX, light music bed, YouTube chapters per question |
| Voice | Hinglish teacher think-aloud (Cartesia TTS, your own cloned voice via env) |
| Per question | READ → THINK ALOUD → EXPLAIN → TICK (answer + why each trap is wrong) → TRICK |
| Doubtful keys | the VO states the book key, then one textbook line |
| Series | one part per paper (Part 1 = first paper, Part 2 = next...), ~30 s per question |
| Approval | script + 3 stills + ~90 s sample first; full render in batches of ~14 questions after the yes |
| End card | your name (configurable); no AI / tool credit on the video |

## Quick start
```bash
# 0. the render engine is the companion repo
git clone https://github.com/swapagrawal14/video-director-skill ../video-director-skill
bash ../video-director-skill/scripts/setup.sh
pip install -r requirements.txt
export VIDEO_DIRECTOR_SKILL=$(cd ../video-director-skill && pwd)
export CARTESIA_API_KEY=...        # never commit
export CARTESIA_VOICE_ID=...       # your voice; never commit

# 1. scaffold a part, then write script.md, scenes.json, pyq.json (docs/SCRIPT_FORMAT.md)
bash scripts/new_part.sh parts/my-book-anatomy-2019
#    put your crops in parts/.../book/*_raw.png and drawings in raw/, then:
python3 scripts/prep_assets.py batch parts/my-book-anatomy-2019

# 2. gates + voice + timing
bash scripts/pipeline.sh parts/my-book-anatomy-2019 check
bash scripts/pipeline.sh parts/my-book-anatomy-2019 project
bash scripts/pipeline.sh parts/my-book-anatomy-2019 voice
bash scripts/pipeline.sh parts/my-book-anatomy-2019 timing

# 3. write scenes.py (template/scenes.py), then stills for approval
STILLS="5 40 80" bash scripts/pipeline.sh parts/my-book-anatomy-2019 stills

# 4. after the yes: batches, then the full chain
python3 scripts/render.py parts/my-book-anatomy-2019 batch 01 14
for s in video audio captions mux finish; do NAME=Part1.mp4 bash scripts/pipeline.sh parts/my-book-anatomy-2019 $s; done
```
`finish` must print **SHIPPABLE**.

## Repo map
```
SKILL.md                 the agent workflow, step by step (start here)
AGENTS.md                pointer for agents that look for it
docs/LAYOUT.md           the split-screen frame, what each hand does, config knobs
docs/SCRIPT_FORMAT.md    script.md per-question template + scenes.json line format
docs/VOICE.md            Hinglish teacher persona, vo vs cap, Cartesia env setup, music + SFX
docs/QA.md               content gate, stills checklist, sample checklist, finish.py, batches, delivery
scripts/                 make_project, check_script, tts_cartesia_ts, prep_assets, render (+ pyqwb toolkit),
                         make_sfx, fix_captions, pipeline.sh, new_part.sh
template/                pyq.json, scenes.json, scenes.py, script.md to start a new part
examples/dental-pulse-oral-radiology-aipg2017/   full 42-question script, the sample's lines + choreography, 3 stills
```

## What is not in this repo
Rendered MP4s, voice clips, API keys / voice ids, and the book's page photos (copyrighted). Each user brings
their own book pages; the stills above show only the small crops used in the sample.

## Credits
Format and pipeline by **Dr. Swapnil Agrawal**. Render engine:
[video-director-skill](https://github.com/swapagrawal14/video-director-skill). MIT licensed.
