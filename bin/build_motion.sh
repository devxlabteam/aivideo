#!/bin/zsh
# build_motion.sh <narration-name> <project-name> [anchor-overrides-json] [source-folder]
# Assemble the narration, transcribe it, resolve the motion plan against it, copy the
# prepared compositions from zoom-motion, generate, check, render and make a 720p preview.
set -e
ROOT=~/REPO/gitlab/ai-videos
SRC=$ROOT/fuentes/${4:-zoom-tutorial}
NARR=$1; PROJ=$2; OVERRIDES=${3:-'{}'}
cd $ROOT
python3 -u bin/narrate.py $SRC/$NARR.json $SRC/$NARR | tail -1
cd $SRC/$NARR
ffmpeg -v error -i voice.wav -ar 16000 -ac 1 -y voice16.wav
rm -f transcript.json
npx --yes hyperframes@0.8.34 transcribe voice16.wav --engine whisper --model medium --language es 2>&1 | sed 's/\x1b\[[0-9;]*[a-zA-Z]//g' | grep -o 'Transcribed.*'
cd $SRC
python3 - "$NARR" "$OVERRIDES" <<'PY'
import json, sys
from pathlib import Path
narr, overrides = sys.argv[1], json.loads(sys.argv[2])
text = Path("plan-motion.json").read_text()
for old, new in overrides.items():          # per-voice anchor fixes, e.g. {"\"at\": \"pizarra\"": "\"at\": \"abrir una\""}
    text = text.replace(old, new)
plan = json.loads(text)
plan["audio"], plan["transcript"], plan["timing"] = f"{narr}/voice.wav", f"{narr}/transcript.json", f"{narr}/timing.json"
timing = {s["id"]: s for s in json.loads(Path(plan["timing"]).read_text())["scenes"]}
for i, sc in enumerate(plan["scenes"]):
    if i: sc["start"] = round(timing[sc["id"]]["start"] - 0.25, 2)
Path(f"plan-motion.{narr}.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
PY
cd $ROOT/completos
if [ "$PROJ" != "zoom-motion" ]; then
  rm -rf $PROJ && mkdir $PROJ && cp -R zoom-motion/{hyperframes.json,meta.json,assets,compositions} $PROJ/
fi
cd $ROOT
python3 bin/full_video.py fuentes/${4:-zoom-tutorial}/plan-motion.$NARR.json completos/$PROJ | grep -E 'warning|scenes'
cd completos/$PROJ
npx --yes hyperframes@0.8.34 check 2>&1 | sed 's/\x1b\[[0-9;]*[a-zA-Z]//g' | grep -E '✗|error\(s\)|WCAG' | head -4
PRODUCER_STREAMING_ENCODE_MAX_DURATION_SECONDS=900 npx --yes hyperframes@0.8.34 render --quality high --output renders/$PROJ.mp4 2>&1 | sed 's/\x1b\[[0-9;]*[a-zA-Z]//g' | tr '\r' '\n' | grep -E '✗|MB ·' | tail -1
ffmpeg -v error -i renders/$PROJ.mp4 -vf scale=1280:720 -c:v libx264 -crf 24 -preset slow -c:a aac -b:a 128k -movflags +faststart -y renders/$PROJ-preview.mp4
echo "preview: completos/$PROJ/renders/$PROJ-preview.mp4"
