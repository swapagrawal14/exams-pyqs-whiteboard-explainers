# Layout: the split-screen frame

16:9, **1920 × 1080, 24 fps**. One locked frame for the whole part; only what is on it changes.

```
x=0                                   x≈948 (split_x)  x=990 (board_x0)                       x=1920
┌──────────────────────────────────────┬┬───────────────────────────────────────────────────────┐
│ Book header text (book.header)       ││ Q2 · Bremsstrahlung  (title, hand-lettered)  [Q 02/42]│ ← tape counter
│                                      ││                                                       │   counter_xy
│ ┌──────────────────────────────────┐ ││   black-marker hand draws the explanation live:       │
│ │ BOOK CROP on a paper card        │ ││   pictures (draw-on), marker lines / arrows,          │
│ │ stem   ▒▒▒▒ yellow highlighter   │ ││   hand-lettered labels, small acting characters       │
│ │ a) ...   ✗ red X (trap)          │ ││                                                       │
│ │ b) ... ◯✓ red band + ring + tick │ ││   ONE red accent per question (key arrow, trick line) │
│ │ c) ...   ✗                       │ ││                                                       │
│ │ d) ...                           │ ││   TRICK: <desi line in red>                           │
│ └──────────────────────────────────┘ ││                                                       │
│ ┌──────────────────────┐             ││ ┌───────────────────────────────────────────────────┐ │
│ │ answer-key strip  ◯  │             ││ │ Roman-Hinglish karaoke captions (board half only) │ │
│ └──────────────────────┘             ││ └───────────────────────────────────────────────────┘ │
└──────────────────────────────────────┴┴───────────────────────────────────────────────────────┘
   warm grey desk (desk_rgb)          wavy red marker divider             whiteboard paper (whiteboard-pro)
```

See the three real stills in `examples/dental-pulse-oral-radiology-aipg2017/storyboard/`.

## LEFT half: the real book, solved by the red-marker hand
- **Book crop, never a retype.** Crop your own photo/scan of the page to ONE question: stem + all options
  (`book/qNN.png`, ~860 px wide on screen). Clean it with `prep_assets.py page` (levels + slight sharpen only).
  Do not redraw, retype or "fix" the book: viewers trust the real page.
- **Header strip** `book/hdr.png` (the paper's section heading) for the intro; **answer-key strip** `book/key.png`
  (the printed key row for that page) parked at the bottom (y≈940) for every question.
- **Card slide-in**: each question's card slides in from the left with a little overshoot on the question's first
  word (`Card(...)`, whoosh SFX).
- **Highlighter reads the stem**: yellow `swipe()` grows under the stem exactly while the VO reads it; the red hand
  pulls it. Orange taps on options while the VO says "chaaron options..."; blue / orange boxes on the words the
  options differ in.
- **Traps**: a red **X** (`trap()`) lands on each wrong option on the VO word that names it.
- **Answer (the TICK moment)**: faint **red band** over the right option, red **ring** on its letter, red **tick** in
  the margin, then a red **ring on the key-strip entry** (`answer()`). Always on the word "answer" / the option letter.

## RIGHT half: the whiteboard, drawn live by the black-marker hand
- The hand draws **while** the VO explains: `pic()` (raster drawing revealed along its strokes), `stroke()` (marker
  lines, arrows, arcs, dashed rays), `label()` (hand-lettered words). Nothing pops in without a hand.
- Things **act** after they are drawn (no frozen board): atoms spin, beams march (`marching`), a character skids,
  an operator steps into the safe zone. That is what keeps it a lesson and not a slideshow.
- **One red accent** per question: the arrow / photon / wedge that carries the point, and the trick line. Black for
  everything else, blue only as a second label colour.
- Title per question top-left of the board (`Q2 · Bremsstrahlung`), trick line at the bottom (y≈900).
- **Q counter** tape strip top-right: `Q 02 / 42` (`counter()`, total from `pyq.json total_questions`).
- **Captions**: Roman Hinglish, karaoke sweep, **bottom of the board half only** (`fix_captions.py` moves them to
  margin_l = board_x0), so the book stays clean.

## Raster only
Every drawing is a PNG (generated on white and keyed with `prep_assets.py key`, or drawn). **No SVG** anywhere,
no vector icons. Red marks (ring, tick, X, arrow) come from one photographed / generated red-marker sheet keyed
with `prep_assets.py marks`.

## Intro and end
- Intro (~10 s): header strip slides in, a page thumbnail, the board title, the paper/year ringed in red,
  "N questions · A to Z", ticks on the first few questions of the page thumbnail.
- End card: the name from `pyq.json end_card`, written by the red hand under the book. **No AI / tool / voice
  credit on the video, ever** (not on screen, not in captions, not in the VO).

## Config knobs (pyq.json `layout`)
`width`, `height`, `fps`, `split_x` (divider), `board_x0` (board content left edge), `desk_rgb`, `divider_rgb`,
`header_xy`, `counter_xy`, `captions {style, margin_l, margin_r, margin_v}`. Hands: `hands.board`
(default `marker-wheatish`), `hands.book` (default `redmarker-wheatish-sleeve`), from video-director-skill's
hand library (`handdrawn/hands/`).
