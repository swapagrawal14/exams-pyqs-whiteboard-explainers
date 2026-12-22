# Voice: Hinglish teacher think-aloud

## Persona
A senior who already cracked the exam, solving the book **with** the viewer: warm, quick, a little playful, never
lecturing. Thinks aloud ("Clue dhoondo: tooth vital hai, toh periapical cyst gaya..."), busts each trap in one line,
ends on a desi trick. Hinglish the way students actually talk: Hindi sentence frame, English technical terms.

## Rules
- **Read the stem short** (drop filler like "All of the following are true EXCEPT" → "Kaunsa galat hai?" only if the
  meaning stays exact).
- **Think aloud before the answer**: what is common to the options, what the clue in the stem is.
- **Every trap gets a reason**, one line each ("Option C, light se electron nikalna, woh photoelectric effect hai").
- **One trick per question**, rhythmic and desi ("6 feet ki doori, 90 se 135 zaroori!").
- **Doubtful book key**: say the book key, then one textbook line (see SCRIPT_FORMAT.md). No rants.
- **No tool talk**: never mention AI, TTS, the voice provider or any software in the VO.
- Pace ≈ 2.4 words/s in a Cartesia clone voice; a line of 15-35 words is a good unit.

## Writing the TTS text (`vo`) vs the caption (`cap`)
| | `vo` (sent to TTS) | `cap` (burned caption) |
|---|---|---|
| Hindi words | Devanagari (`चलो शुरू`) — pronounced right | Roman (`Chalo shuru`) |
| English terms | Latin (`bremsstrahlung radiation`) | same |
| Numbers | spoken form where TTS stumbles (`twenty-seventeen`, `ninety`) | digits (`2017`, `90`) |
| Words | **same count as cap** (check with make_project.py) | **same count as vo** |

Tips: keep hyphenated pairs consistent on both sides ("X-ray" is one token in both); a mismatch shows up as
`COUNT MISMATCH` from `tts_cartesia_ts.py`. Fix that line and re-run just it: `--only N --force`.

## Cartesia setup (keys never in the repo)
```bash
export CARTESIA_API_KEY=...            # your key; never commit, never print, never paste into a file in the repo
export CARTESIA_VOICE_ID=...           # your cloned voice (or a library voice). Name configurable: pyq.json voice.voice_id_env
python3 scripts/tts_cartesia_ts.py <part> --dry-run     # shows what would be sent, says whether both env vars are set
python3 scripts/tts_cartesia_ts.py <part>               # vo/sNN.wav + vo/sNN.words.json, cached (never re-bills a line)
```
Model `sonic-latest`, language `hi` (Hindi + English in one transcript works), raw PCM 44.1 kHz, word timestamps on.
Another TTS can be swapped in: it only has to write `vo/sNN.wav` and `vo/sNN.words.json`
(`[{"word","start","end"}]`, seconds from the clip start). Without word timestamps, video-director-skill's
`words_project.py` falls back to faster-whisper and keeps the caption text.

## Music + SFX
- **Marker SFX** are procedural and royalty-free (`make_sfx.py`): scratch while drawing/writing, a squeaky dab on
  every red mark, a highlighter swish, a whoosh per book card.
- **Music**: a light, calm bed (`video-director-skill scripts/music.py`, mood `calm`), ducked under the voice by
  `mix.py`; whole mix normalised to **-14 LUFS**, true peak ≤ -1 dBTP.
