#!/usr/bin/env python3
"""Build a footage clip that lines up frame by frame with a short's voice track.

The voice clip was composed by cortar.py from several source pieces with a short
room-tone gap between them. This cuts the same pieces from the source video,
extends every piece but the last by that gap so the picture never jumps early,
then measures lip-sync per piece against the voice by cross-correlation and
re-cuts any piece that drifts. Drift of ~60 ms is at the edge of what viewers
notice, so anything above TOLERANCE_MS gets corrected.

    python3 sincronizar.py <source-folder> <slug> <video.mp4> <voice.wav> <out.mp4> [--tail 0.8]
"""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

GAP = 0.35            # must match PAUSA in cortar.py
FPS = 30
TOLERANCE_MS = 20
SR = 16000


def cut(video, start, frames, dest):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", str(video),
         "-frames:v", str(frames), "-c:v", "libx264", "-crf", "19", "-preset", "medium",
         "-r", str(FPS), "-g", str(FPS), "-pix_fmt", "yuv420p",
         "-af", f"atrim=duration={frames / FPS:.4f}", "-c:a", "aac", "-y", str(dest)],
        check=True)


def concat(parts, dest, tmp):
    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-c", "copy", "-y", str(dest)], check=True)


def mono16k(src, dest):
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1",
                    "-ar", str(SR), "-c:a", "pcm_s16le", "-y", str(dest)], check=True)
    with wave.open(str(dest)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)


def lag_ms(footage, voice, start, dur=6.0, max_lag=0.5):
    """Positive: the footage shows the sound later than the voice plays it."""
    a = footage[int(start * SR):int((start + dur) * SR)]
    b = voice[int(start * SR):int((start + dur) * SR)]
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)
    best, best_k = -1e18, 0
    m = int(max_lag * SR)
    for k in range(-m, m + 1, 16):
        c = np.dot(a[k:], b[:n - k]) if k >= 0 else np.dot(a[:k], b[-k:])
        if c > best:
            best, best_k = c, k
    return best_k / SR * 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("slug")
    ap.add_argument("video")
    ap.add_argument("voice")
    ap.add_argument("out")
    ap.add_argument("--tail", type=float, default=0.0,
                    help="extra seconds of picture after the last piece")
    args = ap.parse_args()

    shorts = json.loads((Path(args.folder) / "cortos.json").read_text(encoding="utf-8"))
    pieces = next(s for s in shorts if s["slug"] == args.slug)["piezas"]
    offsets = [0.0] * len(pieces)

    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        voice = mono16k(args.voice, tmp / "voice.wav")
        for attempt in range(3):
            parts, starts, clock = [], [], 0.0
            for i, p in enumerate(pieces):
                last = i == len(pieces) - 1
                length = (p["fin"] - p["inicio"]) + (args.tail if last else GAP)
                frames = round(length * FPS)
                dest = tmp / f"p{i}.mp4"
                cut(args.video, p["inicio"] + offsets[i], frames, dest)
                parts.append(dest)
                starts.append(clock)
                clock += frames / FPS
            joined = tmp / "joined.mp4"
            concat(parts, joined, tmp)
            footage = mono16k(joined, tmp / "footage.wav")

            drift = []
            for i, p in enumerate(pieces):
                span = p["fin"] - p["inicio"]
                probe = starts[i] + min(1.0, span / 4)
                drift.append(lag_ms(footage, voice, probe, dur=min(6.0, span * 0.6)))
            report = " · ".join(f"piece {i + 1} {d:+.0f} ms" for i, d in enumerate(drift))
            print(f"pass {attempt + 1}: {report}")
            if all(abs(d) <= TOLERANCE_MS for d in drift):
                break
            offsets = [o + d / 1000 for o, d in zip(offsets, drift)]

        subprocess.run(["ffmpeg", "-v", "error", "-i", str(joined), "-an", "-c:v", "copy",
                        "-y", args.out], check=True)
    print(f"wrote {args.out} · {clock:.2f}s")


if __name__ == "__main__":
    main()
