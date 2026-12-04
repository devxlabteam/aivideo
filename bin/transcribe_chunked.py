#!/usr/bin/env python3
"""transcribe_chunked.py <audio.wav> <out_transcript.json> [chunk_s=300]
Splits into fixed chunks, transcribes each (whisper medium es), offsets word times, concatenates."""
import json, subprocess, sys, tempfile, os
from pathlib import Path
audio=Path(sys.argv[1]); out=Path(sys.argv[2]); chunk=float(sys.argv[3]) if len(sys.argv)>3 else 300.0
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(audio)],capture_output=True,text=True).stdout)
tmp=Path(tempfile.mkdtemp())
allw=[]; t=0.0; i=0
while t < dur-0.1:
    seg=tmp/f"c{i}.wav"
    subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-t",f"{chunk:.2f}","-i",str(audio),"-ac","1","-ar","16000","-c:a","pcm_s16le","-y",str(seg)],check=True)
    subprocess.run(["npx","hyperframes","transcribe",str(seg),"--dir",str(tmp),"--engine","whisper","--model","medium","--language","es"],capture_output=True,text=True)
    w=json.load(open(tmp/"transcript.json"))
    for x in w: allw.append({"text":x["text"],"start":round(x["start"]+t,3),"end":round(x["end"]+t,3)})
    print(f"  chunk {i} @{t:.0f}s: {len(w)} words")
    t+=chunk; i+=1
json.dump(allw,open(out,"w"),ensure_ascii=False)
print(f"total {len(allw)} words -> {out}")
