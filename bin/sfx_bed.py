#!/usr/bin/env python3
"""Synthesise a subtle sound bed and mix it under an existing voice track.

No sample library: every sound is generated here, so there is nothing to license
and the result is identical on every run.

  whoosh  a band-passed noise swell for scene transitions
  tick    a short soft blip for each point that appears
  riser   a slow rising tone before a section change

    python3 sfx_bed.py <voice.wav> <events.json> <out.wav> [voice_db] [sfx_db]

events.json: [{"t": 12.3, "sound": "whoosh"}, ...]
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000

# Loudness target. HyperFrames duplicates a mono track into both stereo channels
# without attenuating, and EBU R128 sums their energy, so the rendered MP4 reads
# 3 LU hotter than this mono mix. Normalising to -17 lands the delivered file on
# the -14 LUFS social target. Measure the MP4 with ebur128, never this WAV.
DELIVERY_LUFS = -14
MONO_TO_STEREO_GAIN_LU = 3
MIX_LUFS = DELIVERY_LUFS - MONO_TO_STEREO_GAIN_LU


def _env(n, attack, release):
    a = max(1, int(attack * SR))
    r = max(1, int(release * SR))
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a)
    env[-r:] = np.linspace(1, 0, r)
    return env


def whoosh(dur=0.55):
    n = int(dur * SR)
    rng = np.random.default_rng(7)                     # fixed seed: same sound every run
    noise = rng.normal(0, 1, n)
    # sweep a one-pole band by mixing a low-passed copy with a rising cutoff
    out = np.zeros(n)
    y = 0.0
    for i in range(n):
        cutoff = 0.02 + 0.28 * (i / n) ** 2
        y += cutoff * (noise[i] - y)
        out[i] = y
    out *= _env(n, 0.12, 0.30)
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5


def tick(dur=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 880 * t) + 0.4 * np.sin(2 * np.pi * 1320 * t)
    return tone * _env(n, 0.004, 0.14) * 0.32


def riser(dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = np.linspace(180, 420, n)
    tone = np.sin(2 * np.pi * np.cumsum(freq) / SR)
    return tone * _env(n, 0.9, 0.45) * 0.22


SOUNDS = {"whoosh": whoosh, "tick": tick, "riser": riser}


def main(voice, events_file, out, voice_db="0", sfx_db="-21"):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", voice], capture_output=True, text=True).stdout)
    bed = np.zeros(int((dur + 2) * SR))
    cache = {k: f() for k, f in SOUNDS.items()}
    for e in json.loads(Path(events_file).read_text()):
        sound = cache[e["sound"]]
        i = int(float(e["t"]) * SR)
        bed[i:i + len(sound)] += sound * float(e.get("gain", 1.0))
    peak = np.max(np.abs(bed))
    if peak > 1:
        bed /= peak
    tmp = Path(out).with_suffix(".bed.wav")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((bed * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-i", str(tmp), "-filter_complex",
                    f"[0:a]volume={voice_db}dB[v];[1:a]volume={sfx_db}dB[s];[v][s]amix=inputs=2:duration=first:dropout_transition=0,"
                    f"loudnorm=I={MIX_LUFS}:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
                    "-y", out], check=True)
    tmp.unlink()
    n = len(json.loads(Path(events_file).read_text()))
    print(f"{out}: {n} sounds under the voice at {sfx_db} dB, "
          f"mixed to {MIX_LUFS} LUFS mono for a {DELIVERY_LUFS} LUFS render")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
