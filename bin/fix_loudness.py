#!/usr/bin/env python3
"""fix_loudness.py <mp4> [target] — 2-pass loudnorm to target LUFS (default -14), re-mux (video copied)."""
import json, re, subprocess, sys
f = sys.argv[1]; I = sys.argv[2] if len(sys.argv) > 2 else "-14"
# current
cur = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",f,"-map","0:a:0","-vn","-af","ebur128=peak=true","-f","null","-"],
                     capture_output=True, text=True).stderr
m = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", cur)
print("current:", m[-1] if m else "?", "LUFS")
if m and abs(float(m[-1]) - float(I)) < 0.6:
    print("already within 0.6 LU of target; skipping"); sys.exit(0)
# pass 1 measure
out = subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af",f"loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json","-f","null","-"],
                     capture_output=True, text=True).stderr
j = json.loads(out[out.rindex("{"):out.rindex("}")+1])
af = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
      f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:linear=true")
tmp = f + ".fix.mp4"
subprocess.run(["ffmpeg","-v","error","-i",f,"-c:v","copy","-af",af,"-c:a","aac","-b:a","192k","-y",tmp], check=True)
subprocess.run(["mv",tmp,f], check=True)
chk = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",f,"-map","0:a:0","-vn","-af","ebur128=peak=true","-f","null","-"],
                     capture_output=True, text=True).stderr
m2 = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", chk)
print("fixed ->", m2[-1] if m2 else "?", "LUFS")
