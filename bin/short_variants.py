#!/usr/bin/env python3
"""Build both versions of a vertical short from one scene plan.

    python3 short_variants.py <plan.json> <project-dir>

Writes index.html (graphics only) and compositions/with-footage.html (face scenes
use the lip-synced footage from sincronizar.py at assets/video/footage.mp4).
Scene and element times are never typed: each carries an `at` phrase that is
looked up in the clip transcript. An existing index.html is left alone unless
--force is passed, because the user may have edited it in the Studio.

Plan: {"slug", "title", "audio", "transcript", "scenes": [...]}
Scene: {"face": bool, "at": phrase (not on the first), "eyebrow", "h1", "h1_at",
        "type": statement|list|giant (graphics), "items": [{text, at}],
        "notes": [{text, at}], "ghost", "ghost_x", "ghost_y", "y"}
Face scenes show h1 as the lower third and their first note under it.
"""
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

WIDTH, HEIGHT = 1080, 1920
TRANS = 0.42
TAIL = 1.8
GRAPHIC_TRANSITIONS = ["push", "blur", "focus", "squeeze", "fade"]
EASES = ["expo.out", "power3.out", "back.out(1.3)", "power2.out"]


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def markup(text):
    parts = esc(text).split("*")
    html = "".join(p if i % 2 == 0 else f'<span class="accent">{p}</span>'
                   for i, p in enumerate(parts))
    return html.replace("|", "<br>")


def norm(word):
    word = unicodedata.normalize("NFD", word.lower())
    word = "".join(c for c in word if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w.]", "", word).strip(".")


class Transcript:
    def __init__(self, path):
        words = json.loads(Path(path).read_text(encoding="utf-8"))
        self.tokens = [(norm(w["text"]), float(w["start"])) for w in words]

    def find(self, phrase, after):
        target = [norm(p) for p in phrase.split()]
        for i in range(len(self.tokens) - len(target) + 1):
            if self.tokens[i][1] >= after - 0.01 and \
                    [t for t, _ in self.tokens[i:i + len(target)]] == target:
                return self.tokens[i][1]
        raise SystemExit(f'phrase not found after {after:.2f}s: "{phrase}"')


class Scene:
    def __init__(self, index, data, start):
        self.i, self.d, self.start, self.end = index, data, start, None
        self.id = f"s{index + 1}"
        self.times = {}

    @property
    def face(self):
        return bool(self.d.get("face"))

    def resolve(self, transcript):
        lo, hi = self.start + 0.5, self.end - TRANS - 0.3
        keys = [(f"note{n}", x["at"]) for n, x in enumerate(self.d.get("notes", []))]
        keys += [(f"item{n}", x["at"]) for n, x in enumerate(self.d.get("items", []))]
        if self.d.get("h1_at"):
            keys.append(("h1", self.d["h1_at"]))
        for key, at in keys:
            t = transcript.find(at, self.start - 0.3)
            if t > hi:
                print(f"  warning {self.id}: '{at}' at {t:.2f} is after the scene ends ({self.end:.2f})")
            self.times[key] = round(min(max(t, lo), hi), 2)

    def graphics_html(self):
        d, sid = self.d, self.id
        out = ['        <div class="lines"></div>']
        if d.get("ghost"):
            out.append(f'        <div id="{sid}-g" class="ghost" data-layout-allow-overflow '
                       f'style="left: {d.get("ghost_x", 520)}px; top: {d.get("ghost_y", 1180)}px">'
                       f'{esc(d["ghost"])}</div>')
        if d.get("eyebrow"):
            out.append(f'        <div id="{sid}-e" class="eyebrow">{esc(d["eyebrow"])}</div>')
            out.append(f'        <div id="{sid}-r" class="rule"></div>')
        giant = " giant" if d.get("type") == "giant" or (self.face and not d.get("items")) else ""
        out.append(f'        <div class="col" style="top: {d.get("y", 600)}px">')
        out.append(f'          <div id="{sid}-h" class="h1{giant}">{markup(d["h1"])}</div>')
        for n, item in enumerate(d.get("items", [])):
            out.append(f'          <div id="{sid}-i{n}" class="item"><span class="mark"></span>'
                       f'<span class="text">{markup(item["text"])}</span></div>')
        for n, note in enumerate(d.get("notes", [])):
            out.append(f'          <div id="{sid}-n{n}" class="note">{markup(note["text"])}</div>')
        out.append('        </div>')
        return out

    def face_html(self, video_start, track):
        d, sid = self.d, self.id
        dur = round(self.end - video_start + 0.05, 2)
        out = [f'        <div id="{sid}-cam" class="cam" data-layout-allow-overflow>',
               f'          <video id="{sid}-v" src="assets/video/footage.mp4" data-start="{video_start:.2f}" '
               f'data-duration="{dur}" data-media-start="{video_start:.2f}" data-hf-media-start-basis="local" '
               f'data-track-index="{track}" muted playsinline></video>',
               '        </div>',
               '        <div class="vignette"></div><div class="scrim-top"></div><div class="scrim-bottom"></div>']
        if d.get("eyebrow"):
            out.append(f'        <div id="{sid}-e" class="eyebrow face-eyebrow">{esc(d["eyebrow"])}</div>')
        out.append('        <div class="lower">')
        out.append(f'          <div id="{sid}-h" class="big">{markup(d["h1"])}</div>')
        if d.get("notes"):
            out.append(f'          <div id="{sid}-n0" class="small">{markup(d["notes"][0]["text"])}</div>')
        out.append('        </div>')
        return out

    def entrances(self, with_face):
        d, sid, s, t = self.d, self.id, self.start, []
        dur = self.end - s
        h1_t = self.times.get("h1", s + (0.8 if with_face else 0.26))
        if with_face:
            t.append(f'tl.fromTo("#{sid}-cam", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {dur:.2f}, ease: "none" }}, {s:.2f});')
            if d.get("eyebrow"):
                t.append(f'tl.from("#{sid}-e", {{ opacity: 0, y: 18, duration: 0.5, ease: "power2.out" }}, {s + 0.2:.2f});')
            t.append(f'tl.from("#{sid}-h", {{ opacity: 0, y: 60, duration: 0.8, ease: "expo.out" }}, {h1_t:.2f});')
            if d.get("notes"):
                t.append(f'tl.from("#{sid}-n0", {{ opacity: 0, y: 20, duration: 0.55, ease: "power2.out" }}, {self.times["note0"]:.2f});')
            return t
        if d.get("ghost"):
            t.append(f'tl.fromTo("#{sid}-g", {{ opacity: 0, y: 0 }}, {{ opacity: 0.08, y: -90, duration: {dur:.2f}, ease: "none" }}, {s:.2f});')
        if d.get("eyebrow"):
            t.append(f'tl.from("#{sid}-e", {{ opacity: 0, y: 18, duration: 0.5, ease: "power2.out" }}, {s + 0.12:.2f});')
            t.append(f'tl.from("#{sid}-r", {{ scaleX: 0, duration: 0.7, ease: "power3.out" }}, {s + 0.18:.2f});')
        t.append(f'tl.from("#{sid}-h", {{ opacity: 0, y: 62, duration: 0.85, ease: "power3.out" }}, {h1_t:.2f});')
        for n, _ in enumerate(d.get("items", [])):
            t.append(f'tl.from("#{sid}-i{n}", {{ opacity: 0, x: -44, duration: 0.5, ease: "{EASES[n % 4]}" }}, {self.times[f"item{n}"]:.2f});')
        for n, _ in enumerate(d.get("notes", [])):
            t.append(f'tl.from("#{sid}-n{n}", {{ opacity: 0, y: 28, duration: 0.6, ease: "expo.out" }}, {self.times[f"note{n}"]:.2f});')
        return t


def graphic_transition(name, o, n, T):
    o, n = f"#{o}", f"#{n}"
    if name == "push":
        return [f'tl.to("{o}", {{ y: -{HEIGHT}, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ y: {HEIGHT}, opacity: 1 }}, {{ y: 0, opacity: 1, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});']
    if name == "focus":
        return [f'tl.to("{o}", {{ filter: "blur(15px)", duration: {TRANS}, ease: "power1.in" }}, {T:.2f});',
                f'tl.to("{o}", {{ opacity: 0, duration: 0.26, ease: "power2.in" }}, {T + 0.16:.2f});',
                f'tl.fromTo("{n}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.26, ease: "power2.out" }}, {T + 0.16:.2f});']
    if name == "blur":
        return [f'tl.to("{o}", {{ filter: "blur(11px)", scale: 1.03, opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ filter: "blur(11px)", scale: 0.97, opacity: 0 }}, {{ filter: "blur(0px)", scale: 1, opacity: 1, duration: {TRANS - 0.08:.2f}, ease: "power2.inOut" }}, {T + 0.08:.2f});']
    if name == "squeeze":
        return [f'tl.to("{o}", {{ scaleY: 0, transformOrigin: "center top", duration: 0.36, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ scaleY: 0, transformOrigin: "center bottom", opacity: 1 }}, {{ scaleY: 1, opacity: 1, duration: 0.36, ease: "power3.inOut" }}, {T + 0.06:.2f});',
                f'tl.set("{o}", {{ opacity: 0 }}, {T + TRANS:.2f});']
    return [f'tl.to("{o}", {{ opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
            f'tl.fromTo("{n}", {{ opacity: 0 }}, {{ opacity: 1, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});']


def into_face(o, n, T):
    """Text leaves in the first frames so it never ghosts over the face."""
    return [f'tl.to("#{o}", {{ filter: "blur(12px)", scale: 1.03, opacity: 0, duration: 0.18, ease: "power3.out" }}, {T:.2f});',
            f'tl.fromTo("#{n}", {{ filter: "blur(14px)", scale: 1.08, opacity: 0 }}, {{ filter: "blur(0px)", scale: 1, opacity: 1, duration: 0.55, ease: "power2.out" }}, {T:.2f});']


def document(comp_id, scenes, total, voice_dur, track, css, with_face):
    body, lines, face_count = [], [], 0
    for i, sc in enumerate(scenes):
        hidden = "" if i == 0 else " opacity: 0;"
        body.append(f'      <!-- {sc.id} · {"face" if with_face and sc.face else "graphics"} · {sc.start:.2f} -> {sc.end:.2f} -->')
        body.append(f'      <div id="{sc.id}" class="scene" style="z-index: {i + 1};{hidden}">')
        if with_face and sc.face:
            video_start = 0.0 if i == 0 else round(sc.start - TRANS, 2)
            body += sc.face_html(video_start, 2 + face_count % 2)
            face_count += 1
        else:
            body += sc.graphics_html()
        body.append('      </div>')
    for i, sc in enumerate(scenes):
        lines.append(f"      /* {sc.id} · {sc.start:.2f} -> {sc.end:.2f} */")
        lines += [f"      {x}" for x in sc.entrances(with_face and sc.face)]
        if i + 1 < len(scenes):
            nxt, T = scenes[i + 1], round(sc.end - TRANS, 2)
            if with_face and nxt.face:
                chunk = into_face(sc.id, nxt.id, T)
            elif with_face and sc.face:
                chunk = graphic_transition("push" if i % 2 == 0 else "focus", sc.id, nxt.id, T)
            else:
                chunk = graphic_transition(GRAPHIC_TRANSITIONS[i % 5], sc.id, nxt.id, T)
            lines += [f"      {x}" for x in chunk]
    lines.append(f'      tl.to("#fade", {{ opacity: 1, duration: 0.6, ease: "power2.in" }}, {total - 0.65:.2f});')
    return f'''<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={WIDTH}, height={HEIGHT}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="{comp_id}" data-start="0" data-duration="{total}" data-width="{WIDTH}" data-height="{HEIGHT}">
{chr(10).join(body)}
      <div id="fade"></div>
      <audio id="voice" src="assets/audio/voz.wav" data-start="0" data-duration="{voice_dur:.2f}" data-track-index="{track}" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      var tl = gsap.timeline({{ paused: true }});

{chr(10).join(lines)}

      window.__timelines["{comp_id}"] = tl;
    </script>
  </body>
</html>
'''


def build(plan, dest, css, base, force):
    dest = Path(dest)
    (dest / "assets" / "audio").mkdir(parents=True, exist_ok=True)
    (dest / "compositions").mkdir(exist_ok=True)
    shutil.copy(base / plan["audio"], dest / "assets" / "audio" / "voz.wav")
    voice_dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
         str(dest / "assets" / "audio" / "voz.wav")], capture_output=True, text=True).stdout)
    total = round(voice_dur + TAIL, 2)
    transcript = Transcript(base / plan["transcript"])

    scenes, after = [], 0.0
    for i, data in enumerate(plan["scenes"]):
        start = 0.0 if i == 0 else round(transcript.find(data["at"], after), 2)
        scenes.append(Scene(i, data, start))
        after = start + 0.5
    for i, sc in enumerate(scenes):
        sc.end = scenes[i + 1].start if i + 1 < len(scenes) else total
        sc.resolve(transcript)

    index = dest / "index.html"
    if force or not index.exists():
        index.write_text(document("main", scenes, total, voice_dur, 9, css, False), encoding="utf-8")
    else:
        print("  index.html exists, left untouched (use --force to rewrite)")
    (dest / "compositions" / "with-footage.html").write_text(
        document("with-footage", scenes, total, voice_dur, 8, css, True), encoding="utf-8")
    (dest / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components",
                  "assets": "assets"}}, indent=2) + "\n", encoding="utf-8")
    (dest / "meta.json").write_text(json.dumps(
        {"id": plan["slug"], "name": plan["title"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for s in scenes:
        print(f"  {s.id:3} {s.start:6.2f} -> {s.end:6.2f}  {'face    ' if s.face else 'graphics'}  {s.d['h1'][:48]}")
    return total


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    if len(args) != 2:
        sys.exit(__doc__)
    plan_path = Path(args[0])
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    css = (Path(__file__).parent.parent / "plantilla" / "strategy-tall.css").read_text(encoding="utf-8")
    css = "\n".join("      " + l if l.strip() else l for l in css.splitlines())
    total = build(plan, args[1], css, plan_path.parent, "--force" in sys.argv)
    print(f"{plan['slug']}: {total}s -> {args[1]}")
