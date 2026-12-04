#!/usr/bin/env python3
"""Generate a narration track, scene by scene, with a local Chatterbox voice.

Each scene is generated on its own, transcribed with Whisper and compared with
the script. A take that does not match (garbled words, skipped phrase) is thrown
away and generated again, up to MAX_TAKES. Scenes are then trimmed at their
edges, loudness-matched and joined with a fixed gap.

    python3 narrate.py <narracion.json> <out-dir>

Optional "tempo" (e.g. 0.9) slows the whole narration at assembly time.
Writes <out-dir>/scenes/<id>.wav, <out-dir>/voice.wav and <out-dir>/timing.json
({"scenes": [{"id", "start", "end"}], "duration"}).
"""
import difflib
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave
from pathlib import Path

import numpy as np

MAX_TAKES = 4
MIN_MATCH = 0.90
SR = 44100


def norm(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", text).split()


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)


REPO = Path(__file__).resolve().parent.parent


def generate(voice, text, dest):
    """Chatterbox by default: voice may carry "ref_audio" (path from the repo root)
    and "ref_text" with its exact words; without them it uses its built-in voice.

    "engine": "kokoro" switches to the CLI's own local model instead, with "id" as
    the voice (ef_dora is the Spanish one). Kokoro is deterministic — the same text
    always returns the same take — so a line that fails verification has to be
    rewritten, never generated again.
    """
    if voice.get("engine") == "kokoro":
        subprocess.run(["npx", "--yes", "hyperframes", "tts", text,
                        "--voice", voice["id"], "--lang", voice.get("lang", "es"),
                        "--speed", str(voice.get("speed", 1.0)), "-o", str(dest)],
                       capture_output=True, check=True)
        return
    if voice.get("engine") == "elevenlabs":
        # Cloud TTS via ElevenLabs. Needs ELEVENLABS_API_KEY in the environment and a
        # paid tier (free accounts are blocked from library voices over the API). The
        # call is billed per character, so this engine is treated as single-take like
        # kokoro — no retry loop — and verified only by local transcription afterwards.
        import os
        import urllib.request
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not api_key:
            raise RuntimeError("ELEVENLABS_API_KEY not set (export it or add it to your .env)")
        payload = json.dumps({
            "text": text,
            "model_id": voice.get("model_id", "eleven_multilingual_v2"),
            "voice_settings": voice.get("voice_settings", {"stability": 0.5, "similarity_boost": 0.75}),
        }).encode("utf-8")
        fmt = voice.get("output_format", "mp3_44100_128")
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice['id']}?output_format={fmt}"
        req = urllib.request.Request(url, data=payload, headers={
            "xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tf:
            with urllib.request.urlopen(req) as resp:
                tf.write(resp.read())
            raw_mp3 = tf.name
        subprocess.run(["ffmpeg", "-v", "error", "-i", raw_mp3, "-ar", str(SR), "-ac", "1",
                        "-c:a", "pcm_s16le", "-y", str(dest)], check=True)
        os.unlink(raw_mp3)
        return
    extra = []
    if voice.get("ref_audio"):
        ref = REPO / voice["ref_audio"]
        ref_text = voice.get("ref_text") or Path(str(ref).replace(".wav", ".txt")).read_text(encoding="utf-8").strip()
        extra = ["--ref_audio", str(ref), "--ref_text", ref_text]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["python3", "-m", "mlx_audio.tts.generate", "--model", voice["model"],
                        "--lang_code", voice["lang_code"], "--exaggeration", str(voice["exaggeration"]),
                        "--text", text, "--output_path", tmp, "--file_prefix", "take",
                        "--audio_format", "wav", *extra], capture_output=True, check=True)
        takes = sorted(Path(tmp).glob("take*.wav"))
        if len(takes) > 1:   # long text may come back in chunks
            listing = Path(tmp) / "list.txt"
            listing.write_text("".join(f"file '{t}'\n" for t in takes))
            subprocess.run(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                            "-c", "copy", "-y", str(dest)], check=True)
        else:
            takes[0].replace(dest)


def transcribe(path):
    with tempfile.TemporaryDirectory() as tmp:
        clip = Path(tmp) / "clip.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "16000", "-ac", "1", "-y", str(clip)], check=True)
        subprocess.run(["npx", "--yes", "hyperframes@0.8.34", "transcribe", "clip.wav", "--engine", "whisper",
                        "--model", "small", "--language", "es"], cwd=tmp, capture_output=True)
        return " ".join(w["text"] for w in json.loads((Path(tmp) / "transcript.json").read_text()))


def trim(src, dest):
    """Cut leading and trailing silence, keep 60 ms of air, normalise level."""
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.12,areverse,"
                    "loudnorm=I=-17:TP=-2:LRA=9", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le",
                    "-y", str(dest)], check=True)


def main(script_path, out_dir):
    script = json.loads(Path(script_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    (out / "scenes").mkdir(parents=True, exist_ok=True)
    for scene in script["scenes"]:
        final = out / "scenes" / f"{scene['id']}.wav"
        if final.exists():
            print(f"  {scene['id']:9} kept")
            continue
        best = (0.0, None)
        takes = 1 if script["voice"].get("engine") in ("kokoro", "elevenlabs") else MAX_TAKES
        for take in range(1, takes + 1):
            raw = out / "scenes" / f"{scene['id']}.take{take}.wav"
            generate(script["voice"], scene["say"], raw)
            heard = transcribe(raw)
            score = difflib.SequenceMatcher(None, norm(scene["say"]), norm(heard)).ratio()
            print(f"  {scene['id']:9} take {take}: match {score:.2f} · {duration(raw):5.1f}s")
            if score > best[0]:
                best = (score, raw)
            if score >= MIN_MATCH:
                break
        if best[0] < MIN_MATCH:
            print(f"  WARNING {scene['id']}: best take only matched {best[0]:.2f}, listen to it")
        trim(best[1], final)
        for leftover in (out / "scenes").glob(f"{scene['id']}.take*.wav"):
            leftover.unlink()

    # "tempo" below 1 slows the delivery without touching pitch. It is applied at
    # assembly time so verified takes are kept and the change is reversible.
    tempo = float(script.get("tempo", 1.0))
    # A scene may override "gap" with the silence that follows it, which is how a
    # narration is paced: hold after the line that has to land, run on where it
    # should not breathe. Without an override every scene uses the script's gap.
    silence = lambda seconds: np.zeros(int(seconds * SR), dtype=np.int16)
    chunks, timing, t = [], [], 0.0
    for scene in script["scenes"]:
        gap = silence(float(scene.get("gap", script["gap"])))
        source = out / "scenes" / f"{scene['id']}.wav"
        if tempo != 1.0:
            stretched = out / "scenes" / f"{scene['id']}.tempo.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(source), "-af", f"atempo={tempo}",
                            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", "-y", str(stretched)], check=True)
            source = stretched
        with wave.open(str(source)) as w:
            data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if tempo != 1.0:
            source.unlink()
        timing.append({"id": scene["id"], "start": round(t, 3), "end": round(t + len(data) / SR, 3)})
        chunks += [data, gap]
        t += (len(data) + len(gap)) / SR
    voice = np.concatenate(chunks[:-1])
    with wave.open(str(out / "voice.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(voice.tobytes())
    (out / "timing.json").write_text(json.dumps({"scenes": timing, "duration": round(len(voice) / SR, 3)}, indent=1))
    print(f"voice.wav · {len(voice) / SR:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
