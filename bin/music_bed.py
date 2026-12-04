#!/usr/bin/env python3
"""Fit a music bed under a finished voice mix, 12 LU below it.

Voice sits at the delivery target and the bed 12 LU under, which is the ratio
that keeps a documentary bed audible without fighting the words. Both numbers
are measured, never guessed, because a bed trimmed by ear drifts between videos.

    python3 music_bed.py <voice-mix.wav> <music.wav> <out.wav>
    python3 music_bed.py <voice-mix.wav> --silent <out.wav>

--silent writes a silent bed of the same length: the track is wired into the
composition from the start, so adding real music later is replacing one file.
"""
import re
import subprocess
import sys
from pathlib import Path

HEADROOM_LU = 12


def loudness(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                          "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    summary = out.rsplit("Integrated loudness", 1)[-1]
    return float(re.search(r"I:\s*(-?\d+\.?\d*)\s*LUFS", summary).group(1))


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)


def main(voice, music, out):
    seconds = duration(voice)
    if music == "--silent":
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
                        "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", "-y", out], check=True)
        print(f"{out}: cama en silencio de {seconds:.2f}s · sustituye este archivo por la musica")
        return

    voice_lufs = loudness(voice)
    music_lufs = loudness(music)
    target = voice_lufs - HEADROOM_LU
    gain = target - music_lufs
    subprocess.run(["ffmpeg", "-v", "error", "-i", music, "-af",
                    f"volume={gain:.2f}dB,afade=t=in:st=0:d=1.2,"
                    f"afade=t=out:st={max(seconds - 2.0, 0):.3f}:d=2.0",
                    "-t", f"{seconds:.3f}", "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
                    "-y", out], check=True)
    print(f"{out}: voz {voice_lufs:.1f} LUFS · cama {music_lufs:.1f} -> {target:.1f} LUFS "
          f"({gain:+.1f} dB) · {seconds:.2f}s")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
