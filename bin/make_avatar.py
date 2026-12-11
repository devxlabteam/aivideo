#!/usr/bin/env python3
"""Generate a HeyGen presenter-avatar clip lip-synced to a narration track.

The clip is meant to be dropped into a corto/video as a circular "cam" overlay
(white ring, avatar inside, keeping its own studio background) or, with --cutout,
as a background-removed full-bleed presenter.

    python3 make_avatar.py <narration.wav> <out-dir>
        [--avatar Luca_public] [--aspect 9:16] [--engine avatar_iii] [--cutout]

Lip-sync comes from the SAME audio the corto already plays, so in the composition
the avatar <video> is muted and the corto's own voice track stays audible — the
mouth matches perfectly and there is no double audio.

Auth: uses the heygen CLI OAuth session (the free-usage path). It explicitly
drops HEYGEN_API_KEY from the environment so the (billed, possibly empty) API
wallet is never used. Run `heygen auth login --oauth` once beforehand.

Gotchas baked in here (learned the hard way):
  - `avatar_id` must be a LOOK id (e.g. "Luca_public"), not the group id from
    `heygen avatar list`. List looks with `heygen avatar looks list --group-id <g>`.
  - Public studio avatars only accept engine `avatar_iii`; the CLI default
    (heygen-avatar-6-turbo) and Avatar IV/V are rejected.
  - `audio_asset_id` is top-level and mutually exclusive with script/voice_id.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path


def heygen_bin():
    local = Path.home() / ".local" / "bin" / "heygen"
    if local.exists():
        return str(local)
    found = shutil.which("heygen")
    if not found:
        sys.exit("heygen CLI not found. Install it and run: heygen auth login --oauth")
    return found


def oauth_env():
    """Environment with the API key removed, forcing the OAuth free-usage path."""
    env = dict(os.environ)
    env.pop("HEYGEN_API_KEY", None)
    env["PATH"] = str(Path.home() / ".local" / "bin") + os.pathsep + env.get("PATH", "")
    return env


def run_json(cmd, env):
    """Run a heygen command and parse the JSON object from its stdout.

    The CLI may print a warning line (e.g. about the default engine) before the
    JSON, so parsing starts at the first brace.
    """
    out = subprocess.run(cmd, capture_output=True, text=True, env=env).stdout
    start = out.find("{")
    if start < 0:
        sys.exit(f"no JSON in output:\n{out}")
    data = json.loads(out[start:])
    if "error" in data:
        sys.exit(f"heygen error: {json.dumps(data['error'])}")
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("narration", help="narration .wav the avatar lip-syncs to")
    ap.add_argument("out_dir", help="directory for avatar.mp4 (and avatar.webm with --cutout)")
    ap.add_argument("--avatar", default="Luca_public", help="avatar LOOK id (default Luca_public)")
    ap.add_argument("--aspect", default="9:16", help="aspect_ratio (default 9:16)")
    ap.add_argument("--engine", default="avatar_iii", help="engine type (default avatar_iii)")
    ap.add_argument("--cutout", action="store_true",
                    help="also write a transparent avatar.webm via hyperframes remove-background")
    args = ap.parse_args()

    hey = heygen_bin()
    env = oauth_env()
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    narration = Path(args.narration)
    if not narration.exists():
        sys.exit(f"narration not found: {narration}")

    print("· uploading narration as a HeyGen asset ...")
    asset = run_json([hey, "asset", "create", "--file", str(narration)], env)
    asset_id = asset["data"]["asset_id"]
    print(f"  asset_id={asset_id}")

    body = {
        "type": "avatar",
        "avatar_id": args.avatar,
        "audio_asset_id": asset_id,
        "aspect_ratio": args.aspect,
        "engine": {"type": args.engine},
    }
    print(f"· creating avatar video ({args.avatar}, {args.engine}, {args.aspect}) — waiting for render ...")
    video = run_json([hey, "video", "create", "--wait", "--timeout", "9m",
                      "-d", json.dumps(body)], env)
    data = video["data"]
    if data.get("status") != "completed":
        sys.exit(f"render not completed: status={data.get('status')}")
    url = data["video_url"]

    mp4 = out / "avatar.mp4"
    print(f"· downloading → {mp4}")
    urllib.request.urlretrieve(url, mp4)

    if args.cutout:
        webm = out / "avatar.webm"
        print(f"· removing background → {webm}")
        subprocess.run(["npx", "--yes", "hyperframes", "remove-background",
                        str(mp4), "-o", str(webm), "--quality", "balanced"], check=True)

    print("done.")
    print("\nCircle-cam markup (preferred — no background removal):")
    print("""  <div id="luca-cam" style="position:absolute; left:64px; bottom:150px; width:430px; height:430px;
       border-radius:50%; overflow:hidden; background:#fff; border:12px solid #fff; z-index:850;
       box-shadow:0 14px 44px rgba(0,0,0,.6)">
    <video id="luca" src="assets/video/avatar.mp4"
      data-start="0" data-duration="<narration-s>" data-media-start="0" data-hf-media-start-basis="local"
      data-track-index="20" muted playsinline
      style="width:100%;height:100%;object-fit:cover;object-position:center 38%;display:block"></video>
  </div>""")


if __name__ == "__main__":
    main()
