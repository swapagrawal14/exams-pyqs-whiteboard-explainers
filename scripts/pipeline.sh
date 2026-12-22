#!/usr/bin/env bash
# One part, end to end, in the order SKILL.md describes. Each stage can be run alone:
#   bash scripts/pipeline.sh <project-dir> <stage>
# stages (in order):
#   check    script gate (vo/cap counts, answer + trick per question, no tool/AI credit)
#   project  pyq.json + scenes.json -> project.json
#   voice    Cartesia TTS per line (needs CARTESIA_API_KEY + CARTESIA_VOICE_ID in the env) -> vo/
#   timing   timing.json + words.json (final timeline)
#   stills   storyboard stills at the times given in STILLS="t1 t2 t3" (default: 3 spread over the part)
#   video    all frames -> video_only.mp4 (JOBS=4 CHUNK=300)
#   audio    sfx events -> sfx bed, music bed, mix (-14 LUFS)
#   captions karaoke captions in the board half + chapters + SRT
#   mux      -> $NAME (default part.mp4) with burned captions + chapters
#   finish   video-director-skill finish.py gates (must print SHIPPABLE)
#   all      check..finish (stops for nothing: use it only AFTER the user approved the stills + sample)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PRJ="${1:?usage: pipeline.sh <project-dir> <stage>}"; STAGE="${2:?stage}"
VDS="${VIDEO_DIRECTOR_SKILL:-$(cd "$HERE/../.." && pwd)/video-director-skill}"
[ -f "$VDS/handdrawn/hd.py" ] || { echo "video-director-skill not found at $VDS (set VIDEO_DIRECTOR_SKILL)"; exit 1; }
export VIDEO_DIRECTOR_SKILL="$VDS"
NAME="${NAME:-part.mp4}"; JOBS="${JOBS:-4}"; CHUNK="${CHUNK:-300}"; SAMPLE="${SAMPLE:-}"

run() {
case "$1" in
  check)    python3 "$HERE/check_script.py" "$PRJ" ${SAMPLE:+--sample} ;;
  project)  python3 "$HERE/make_project.py" "$PRJ" ;;
  voice)    python3 "$HERE/tts_cartesia_ts.py" "$PRJ" ;;
  timing)   python3 "$VDS/scripts/build_timing.py" "$PRJ" && python3 "$VDS/scripts/words_project.py" "$PRJ" ;;
  stills)   S="${STILLS:-$(python3 -c "import json;d=json.load(open('$PRJ/timing.json'))['duration'];print(' '.join(str(round(d*f,1)) for f in (.08,.5,.9)))")}"
            python3 "$HERE/render.py" "$PRJ" stills $S ;;
  video)    python3 "$HERE/render.py" "$PRJ" all --jobs "$JOBS" --chunk "$CHUNK" ;;
  audio)    python3 "$HERE/render.py" "$PRJ" events && python3 "$HERE/make_sfx.py" "$PRJ" \
            && python3 "$VDS/scripts/music.py" "$PRJ" && python3 "$VDS/scripts/mix.py" "$PRJ" ;;
  captions) python3 "$VDS/scripts/captions.py" "$PRJ/words.json" "$PRJ/captions.ass" --w 1920 --h 1080 --project "$PRJ" \
            && python3 "$HERE/fix_captions.py" "$PRJ" && python3 "$VDS/scripts/chapters.py" "$PRJ" "$PRJ/words.json" ;;
  mux)      python3 "$HERE/render.py" "$PRJ" plan && python3 "$VDS/scripts/mux.py" "$PRJ" "$NAME" ;;
  finish)   python3 "$VDS/scripts/finish.py" "$PRJ" "$PRJ/$NAME" "$PRJ/captions.ass" ;;
  all)      for s in check project voice timing video audio captions mux finish; do echo "== $s"; run "$s"; done ;;
  *)        sed -n '2,17p' "$0"; exit 2 ;;
esac
}
run "$STAGE"
