#!/usr/bin/env python3
"""Build a Chatterbox reference clip from one speaker of an OpenSLR Spanish corpus.

The Google crowdsourced Latin American Spanish corpora (OpenSLR 71-75, CC BY-SA 4.0)
were recorded by consenting volunteers for speech synthesis. Each file is one
studio sentence. A good reference is the same speaker, statements rather than
questions (flat question contours leak into the clone), about 15 s in total.

    python3 voice_reference.py <corpus-dir> <speaker-id> <out-dir> [seconds]

Writes <out-dir>/reference.wav (44.1 kHz mono) and reference.txt with the exact text.
"""
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100
PAUSE = 0.35


def clean(text):
    # the corpus marks spelled letters as "a_letter"
    return re.sub(r"(\w)_letter", r"\1", text).strip()


def main(corpus, speaker, out, target):
    corpus, out = Path(corpus), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = [l.rstrip("\n").split("\t") for l in open(corpus / "line_index.tsv", encoding="utf-8")]
    rows = [(f, clean(t)) for f, t in rows if f.startswith(speaker + "_")]
    # statements of medium length read most naturally
    rows = [(f, t) for f, t in rows if "?" not in t and "¡" not in t and 8 <= len(t.split()) <= 18]
    chunks, texts, total = [], [], 0.0
    silence = np.zeros(int(PAUSE * SR), dtype=np.int16)
    for name, text in rows:
        tmp = out / "part.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(corpus / f"{name}.wav"), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", "-y", str(tmp)], check=True)
        with wave.open(str(tmp)) as w:
            data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        tmp.unlink()
        chunks += [data, silence]
        texts.append(text)
        total += len(data) / SR + PAUSE
        if total >= target:
            break
    raw = out / "raw.wav"
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.concatenate(chunks[:-1]).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(raw), "-af", "highpass=f=75,loudnorm=I=-18:TP=-2:LRA=9",
                    "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", "-y", str(out / "reference.wav")], check=True)
    raw.unlink()
    (out / "reference.txt").write_text(" ".join(texts) + "\n", encoding="utf-8")
    print(f"{speaker}: {len(texts)} sentences · {total:.1f}s -> {out}/reference.wav")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) == 5 else 15.0)
