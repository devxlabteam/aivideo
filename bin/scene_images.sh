#!/bin/zsh
# scene_images.sh <imagenes.json> <project-dir>: generate every scene image in the spec through the local ComfyUI.
cd ~/REPO/gitlab/ai-videos
SPEC=${1:?imagenes.json}
TMP=$(mktemp -d)
cd ~/REPO/ComfyUI && (venv/bin/python main.py --listen 127.0.0.1 --port 8188 > $TMP/comfy.log 2>&1 &)
cd ~/REPO/gitlab/ai-videos
curl -s --retry 40 --retry-connrefused --retry-delay 3 -m 5 http://127.0.0.1:8188/system_stats > /dev/null || { echo "ComfyUI did not start"; exit 1; }
for id in $(python3 -c "import json;print(' '.join(i['id'] for i in json.load(open('$SPEC'))['images']))"); do
  python3 - "$SPEC" "$id" "$TMP/$id.json" <<'PY'
import json, sys
spec = json.load(open(sys.argv[1])); img = next(i for i in spec["images"] if i["id"] == sys.argv[2])
one = {k: v for k, v in spec.items() if k != "images"} | img | {"slug": f"{spec['slug']}-{img['id']}"}
json.dump(one, open(sys.argv[3], "w"))
PY
  python3 bin/cover_image.py $TMP/$id.json ${2:?project}/assets/img/$id | tail -1
done
pkill -f "ComfyUI/main.py --listen 127.0.0.1 --port 8188"
echo done
