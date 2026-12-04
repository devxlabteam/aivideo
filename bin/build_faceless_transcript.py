#!/usr/bin/env python3
"""Build a word-level transcript and a silence table for a TTS narration.

A long voice.wav drifts under Whisper, so each scene is transcribed on its own
(short, no drift) and its words are shifted by the scene's start in timing.json.
Silences come from a silencedetect pass over the whole voice.wav.

    python3 build_faceless_transcript.py <voz-dir> <transcript.json> <silencios.tsv>

<voz-dir> holds scenes/<id>.wav, voice.wav and timing.json (from narrate.py).
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def transcribe(path, tmp):
    clip = Path(tmp) / "clip.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "16000", "-ac", "1",
                    "-y", str(clip)], check=True)
    subprocess.run(["npx", "--yes", "hyperframes@0.8.34", "transcribe", "clip.wav",
                    "--engine", "whisper", "--model", "small", "--language", "es"],
                   cwd=tmp, capture_output=True)
    return json.loads((Path(tmp) / "transcript.json").read_text())


def main(voz_dir, out_transcript, out_silences):
    voz = Path(voz_dir)
    timing = json.loads((voz / "timing.json").read_text())
    words = []
    wi = 0
    with tempfile.TemporaryDirectory() as tmp:
        for sc in timing["scenes"]:
            wav = voz / "scenes" / f"{sc['id']}.wav"
            start = sc["start"]
            got = transcribe(wav, tmp)
            for w in got:
                words.append({"text": w["text"],
                              "start": round(w["start"] + start, 3),
                              "end": round(w["end"] + start, 3),
                              "id": f"w{wi}"})
                wi += 1
            print(f"  {sc['id']}: {len(got)} words @ +{start:.2f}s")
    Path(out_transcript).write_text(json.dumps(words, ensure_ascii=False))
    print(f"transcript: {len(words)} words -> {out_transcript}")

    # silencedetect over the full voice.wav
    voice = voz / "voice.wav"
    res = subprocess.run(["ffmpeg", "-v", "info", "-i", str(voice), "-af",
                          "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"],
                         capture_output=True, text=True)
    log = res.stderr
    starts = [float(m) for m in re.findall(r"silence_start: ([0-9.]+)", log)]
    ends = [float(m) for m in re.findall(r"silence_end: ([0-9.]+)", log)]
    rows = []
    for s, e in zip(starts, ends):
        rows.append(f"{s:.3f}\t{e:.3f}")
    Path(out_silences).write_text("\n".join(rows) + "\n")
    print(f"silences: {len(rows)} spans -> {out_silences}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
