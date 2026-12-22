# Example: Dental Pulse Vol-3 · Oral Radiology PYQs, Part 1 (AIPG 2017)

The first real part made with this format (Dec 2026), for NEET MDS revision.

| File | What it is |
|---|---|
| `script.md` | the full approved script: intro, all 42 questions (Q1-Q41 incl. 40A/40B) with LEFT / WB / VO / TRICK, outro, runtime estimate (~21-24 min, A/B split option), the 6 doubtful book keys (⚠) with their textbook lines, facts to verify |
| `scenes.json` | the ~96 s approval **sample** as spoken lines: intro + Q2 (Bremsstrahlung) + Q3 (position-distance rule), TTS text in Devanagari + English, Roman-Hinglish captions token for token |
| `scenes.py` | the sample's choreography, exactly as rendered: highlighter reads, red X on traps, band + ring + tick, key strip ring, the atom that spins, the electron character that is tugged, bends and skids, the X-ray photon, the top-view head with the 90-135° safe wedge and an operator who steps into it |
| `pyq.json` | the part's settings (book header, paper, 42 questions, end card, voice env name, drawings) |
| `storyboard/` | the 3 approval stills (intro title, Q2 mid-explanation, Q3 tick moment) |

Not included: the book page photos (`book/`, copyrighted), the board drawings and red-mark sheet (`img/`, `raw/`),
the voice clips and the rendered MP4. To re-render this sample you need your own copy of the book pages
cropped to the same questions (coordinates in `scenes.py` are measured on those crops).

Pipeline that made it: `make_project.py` → `tts_cartesia_ts.py` (her cloned voice, id from env) →
`build_timing.py` + `words_project.py` → `render.py` (stills, then chunks) → `make_sfx.py` → `music.py` (calm) →
`mix.py` (-14 LUFS) → `captions.py` (karaoke-sweep) + `fix_captions.py` → `chapters.py` → `mux.py` →
`finish.py` **SHIPPABLE**.
