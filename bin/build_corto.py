#!/usr/bin/env python3
"""Build a 9:16 short (1080x1920) from one scene plan, in any wide/tall CSS theme.

    python3 build_corto.py <plan.json> <project-dir> <clips-dir>

Plan: {slug, title, audio (rel to plan dir), transcript (rel to plan dir),
       css? (template file in plantilla/, default teal-tall.css),
       scenes:[{type: statement|giant|list, bg (clip name), at (not on first),
                eyebrow?, h1, h1_at?, notes:[{text,at}], items:[{text,at}]}]}
Clips are copied from <clips-dir>/<bg>.mp4 into assets/video/.
Times are looked up in the word-level transcript; nothing is typed by hand.
"""
import json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

W, H = 1080, 1920
TAIL = 1.8
TRANS = 0.42


def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def markup(t):
    parts = esc(t).split("*")
    return "".join(p if i % 2 == 0 else f'<span class="accent">{p}</span>'
                   for i, p in enumerate(parts)).replace("|", "<br>")
def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", w)


class Transcript:
    def __init__(self, path):
        words = json.loads(Path(path).read_text(encoding="utf-8"))
        self.toks = [(norm(x["text"]), float(x["start"])) for x in words if norm(x["text"])]
    def find(self, phrase, after):
        tgt = [norm(p) for p in phrase.split() if norm(p)]
        n = len(tgt)
        for i in range(len(self.toks) - n + 1):
            if self.toks[i][1] < after - 0.01: continue
            if [t for t, _ in self.toks[i:i + n]] == tgt: return self.toks[i][1]
        for word in sorted((w for w in tgt if len(w) >= 4), key=len, reverse=True):
            for tok, s in self.toks:
                if after - 0.01 <= s <= after + 30 and (tok == word or tok.startswith(word[:5])):
                    print(f'    note: "{phrase}" -> "{tok}" @{s:.2f}'); return s
        print(f'    MISSING: "{phrase}" after {after:.2f}'); return after + 1.0


def main(plan_path, dest, clips):
    plan_path, dest, clips = Path(plan_path), Path(dest), Path(clips)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    base = plan_path.parent
    (dest / "assets" / "audio").mkdir(parents=True, exist_ok=True)
    (dest / "assets" / "video").mkdir(parents=True, exist_ok=True)
    (dest / "compositions").mkdir(exist_ok=True)
    shutil.copy(base / plan["audio"], dest / "assets" / "audio" / "voz.wav")
    voice_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", str(dest / "assets" / "audio" / "voz.wav")], capture_output=True, text=True).stdout)
    total = round(voice_dur + TAIL, 2)
    tr = Transcript(base / plan["transcript"])

    scs = plan["scenes"]
    starts, after = [], 0.0
    for i, d in enumerate(scs):
        s = 0.0 if i == 0 else round(tr.find(d["at"], after), 2)
        starts.append(s); after = s + 0.5
    ends = [starts[i + 1] if i + 1 < len(scs) else total for i in range(len(scs))]

    here = Path(__file__).resolve().parent
    css_name = plan.get("css", "teal-tall.css")
    css_path = next((p for p in [here / css_name, here.parent / "plantilla" / css_name]
                     if p.exists()), None)
    if not css_path:
        raise SystemExit(f"CSS template not found: {css_name}")
    css = css_path.read_text(encoding="utf-8")

    body, tl = [], ["      window.__timelines = window.__timelines || {};",
                    "      var tl = gsap.timeline({ paused: true });", ""]
    for bg in dict.fromkeys(d["bg"] for d in scs):
        src = clips / f"{bg}.mp4"
        if src.exists(): shutil.copy(src, dest / "assets" / "video" / f"{bg}.mp4")
        else: print(f"  WARN clip missing: {src}")

    for i, d in enumerate(scs):
        sid = f"s{i+1}"; st, en = starts[i], ends[i]
        cam_start = 0.0 if i == 0 else round(st - TRANS, 2)
        cam_dur = round(en - cam_start + 0.05, 2)
        trk = 10 + i
        z = i + 1
        op = "" if i == 0 else " opacity: 0;"
        body.append(f'      <!-- {sid} · {st:.2f} -> {en:.2f} -->')
        body.append(f'      <div id="{sid}" class="scene" style="z-index: {z};{op}">')
        body.append(f'        <div id="{sid}-cam" class="cam" data-layout-allow-overflow>')
        body.append(f'          <video id="{sid}-bg" src="assets/video/{d["bg"]}.mp4" data-start="{cam_start:.2f}" '
                    f'data-duration="{cam_dur:.2f}" data-media-start="0" data-hf-media-start-basis="local" '
                    f'data-track-index="{trk}" muted playsinline></video>')
        body.append('        </div>')
        body.append('        <div class="veil"></div>')
        if d.get("eyebrow"):
            body.append(f'        <div id="{sid}-e" class="eyebrow">{esc(d["eyebrow"])}</div>')
            body.append(f'        <div id="{sid}-r" class="rule"></div>')
        body.append('        <div class="col" style="top: 600px">')
        gi = " giant" if d.get("type") == "giant" else ""
        body.append(f'          <div id="{sid}-h" class="h1{gi}">{markup(d["h1"])}</div>')
        for n, it in enumerate(d.get("items", [])):
            body.append(f'          <div id="{sid}-i{n}" class="item"><span class="mark"></span>'
                        f'<span class="text">{markup(it["text"])}</span></div>')
        for n, nt in enumerate(d.get("notes", [])):
            body.append(f'          <div id="{sid}-n{n}" class="note">{markup(nt["text"])}</div>')
        body.append('        </div>')
        body.append('      </div>')

        # timeline
        scene_dur = round(en - st, 2)
        tl.append(f'      /* {sid} · {st:.2f} -> {en:.2f} */')
        tl.append(f'      tl.fromTo("#{sid}-cam", {{ scale: 1.0 }}, {{ scale: 1.08, duration: {scene_dur:.2f}, ease: "none" }}, {st:.2f});')
        if d.get("eyebrow"):
            tl.append(f'      tl.from("#{sid}-e", {{ opacity: 0, y: 18, duration: 0.5, ease: "power2.out" }}, {st+0.12:.2f});')
            tl.append(f'      tl.from("#{sid}-r", {{ scaleX: 0, duration: 0.7, ease: "power3.out" }}, {st+0.18:.2f});')
        h1t = round(tr.find(d["h1_at"], st), 2) if d.get("h1_at") else round(st + 0.26, 2)
        tl.append(f'      tl.from("#{sid}-h", {{ opacity: 0, y: 62, duration: 0.85, ease: "power3.out" }}, {h1t:.2f});')
        for n, it in enumerate(d.get("items", [])):
            t = round(tr.find(it["at"], st), 2) if it.get("at") else round(st + 1.0 + n * 0.6, 2)
            tl.append(f'      tl.from("#{sid}-i{n}", {{ opacity: 0, y: 40, duration: 0.6, ease: "back.out(1.3)" }}, {t:.2f});')
        for n, nt in enumerate(d.get("notes", [])):
            t = round(tr.find(nt["at"], st), 2) if nt.get("at") else round(st + 1.5 + n * 0.6, 2)
            tl.append(f'      tl.from("#{sid}-n{n}", {{ opacity: 0, y: 28, duration: 0.6, ease: "expo.out" }}, {t:.2f});')
        # transition out to next
        if i + 1 < len(scs):
            tp = round(ends[i] - TRANS, 2)
            nxt = f"s{i+2}"
            if i % 2 == 0:  # vertical push
                tl.append(f'      tl.to("#{sid}", {{ y: -1920, duration: 0.42, ease: "power3.inOut" }}, {tp:.2f});')
                tl.append(f'      tl.fromTo("#{nxt}", {{ y: 1920, opacity: 1 }}, {{ y: 0, opacity: 1, duration: 0.42, ease: "power3.inOut" }}, {tp:.2f});')
            else:  # blur
                tl.append(f'      tl.to("#{sid}", {{ filter: "blur(11px)", scale: 1.03, opacity: 0, duration: 0.42, ease: "power2.inOut" }}, {tp:.2f});')
                tl.append(f'      tl.fromTo("#{nxt}", {{ filter: "blur(11px)", scale: 0.97, opacity: 0 }}, {{ filter: "blur(0px)", scale: 1, opacity: 1, duration: 0.34, ease: "power2.inOut" }}, {tp+0.08:.2f});')
    tl.append(f'      tl.to("#fade", {{ opacity: 1, duration: 0.6, ease: "power2.in" }}, {total-0.65:.2f});')
    tl.append('')
    tl.append('      window.__timelines["main"] = tl;')

    html = f'''<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
      <div id="fade"></div>
      <audio id="voice" src="assets/audio/voz.wav" data-start="0" data-duration="{voice_dur:.2f}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
{chr(10).join(tl)}
    </script>
  </body>
</html>
'''
    (dest / "index.html").write_text(html, encoding="utf-8")
    (dest / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}}, indent=2) + "\n")
    (dest / "meta.json").write_text(json.dumps({"id": plan["slug"], "name": plan["title"]}, ensure_ascii=False, indent=2) + "\n")
    print(f"{plan['slug']}: {total}s, {len(scs)} scenes -> {dest/'index.html'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
