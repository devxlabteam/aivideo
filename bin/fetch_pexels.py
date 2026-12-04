#!/usr/bin/env python3
"""fetch_pexels.py <out_dir> <queries.json>
queries.json: {"name": ["query1","query2"], ...}  -> downloads <out_dir>/<name>.mp4 (landscape, SDR)."""
import json, os, subprocess, sys, time
from pathlib import Path
TOKEN=os.environ["PEXELS_API_TOKEN"]
OUT=Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
CLIPS=json.load(open(sys.argv[2]))
def search(q,per=15):
    url=f"https://api.pexels.com/videos/search?query={q.replace(' ','+')}&orientation=landscape&per_page={per}"
    r=subprocess.run(["curl","-s","-H",f"Authorization: {TOKEN}",url],capture_output=True,text=True)
    try:return json.loads(r.stdout).get("videos",[])
    except:return []
def pick(v):
    c=[f for f in v["video_files"] if f.get("width",0)>=f.get("height",0) and f.get("height",0)<=1920 and f.get("file_type")=="video/mp4"]
    c.sort(key=lambda f:abs((f.get("height") or 0)-1080));return c[0] if c else None
rep={}
for name,qs in CLIPS.items():
    dest=OUT/f"{name}.mp4"
    if dest.exists(): print(f"{name}: exists"); rep[name]="exists"; continue
    seen={}
    for q in qs:
        for v in search(q):
            if 5<=v.get("duration",0)<=30: seen[v["id"]]=v
        time.sleep(0.3)
    got=False
    for v in sorted(seen.values(),key=lambda v:abs(v["duration"]-11))[:6]:
        f=pick(v)
        if not f:continue
        subprocess.run(["curl","-s","-L","-o",str(dest),f["link"]],check=True)
        ct=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer","-of","csv=p=0",str(dest)],capture_output=True,text=True).stdout.strip()
        if ct in ("arib-std-b67","smpte2084"): dest.unlink(missing_ok=True); continue
        rep[name]={"id":v["id"],"dur":v["duration"],"url":v.get("url")}
        print(f"{name}: {v['id']} {v['duration']}s"); got=True; break
    if not got: print(f"{name}: NONE")
(OUT/"_pexels_report.json").write_text(json.dumps(rep,ensure_ascii=False,indent=1))
print("done",sum(1 for v in rep.values() if v!='exists' and v!='NONE'))
