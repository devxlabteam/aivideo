#!/usr/bin/env python3
"""Build a full-length 16:9 HyperFrames project from a long video's own audio.

No footage: every scene is typography over the strategy palette. Times are never
typed by hand. Each scene and each element carries an `at` phrase that is looked
up word by word in the Whisper transcript, so it appears when it is spoken.

    python3 full_video.py <plan.json> <project-dir>

Plan: {"slug", "title", "audio", "transcript", "style", "scenes": [...]}
Scene types: title, statement, list, question, steps, closing.
Any non-steps scene may carry "image": "assets/img/x.png" as a full-bleed background,
or "video": {"src", "box"} to show the source clip inside a phone-shaped frame.
Markup in plan text: *accent* and | for a forced line break. Nothing else.
"""
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

WIDTH, HEIGHT = 1920, 1080
TRANS = 0.5
TAIL = 1.6
TRANSITIONS = ["push", "blur", "focus", "squeeze", "fade"]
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
        """Start of the first occurrence of `phrase` at or after `after` seconds."""
        target = [norm(p) for p in phrase.split()]
        n = len(target)
        for i in range(len(self.tokens) - n + 1):
            if self.tokens[i][1] < after - 0.01:
                continue
            if [t for t, _ in self.tokens[i:i + n]] == target:
                return self.tokens[i][1]
        # another voice or another transcription may spell the phrase differently
        # ("recibe" heard as "recibió"): fall back to its longer words, nearest first
        for word in sorted((w for w in target if len(w) >= 4), key=len, reverse=True):
            for tok, start in self.tokens:
                if after - 0.01 <= start <= after + 40 and (tok == word or word[:5] in tok):
                    print(f'  note: "{phrase}" not found, anchored on "{tok}" at {start:.2f}')
                    return start
        raise SystemExit(f'phrase not found after {after:.2f}s: "{phrase}"')


class Scene:
    base = Path(".")

    def __init__(self, index, data, start):
        self.i, self.d, self.start = index, data, start
        self.end = None
        self.id = f"s{index + 1}"
        self.times = {}

    def resolve(self, transcript):
        """Element times come from the transcript, clamped so they never fire
        before the scene's own entrance or after its exit transition starts."""
        lo, hi = self.start + 0.6, self.end - TRANS - 0.4
        for key, at in self.anchors():
            t = transcript.find(at, self.start - 0.3)
            if t > hi:
                print(f"  warning {self.id}: '{at}' at {t:.2f} falls after the scene ends ({self.end:.2f})")
            self.times[key] = round(min(max(t, lo), hi), 2)
        for n, g in enumerate(self.d.get("graphics", [])):
            # a mount phrase can start a hair before the scene boundary
            start = transcript.find(g["at"], self.start - 1.0) if g.get("at") else self.start + 0.3
            g["_start"] = round(min(max(start, self.start + 0.3), hi), 2)
            g["_cues"] = [round(max(transcript.find(c, self.start - 0.3) - g["_start"], 0.2), 2)
                          for c in g.get("cues", [])]
        cursor = self.d.get("cursor")
        if cursor:
            for key in ("move_at", "click_at"):
                cursor["_" + key] = round(min(max(transcript.find(cursor[key], self.start - 0.3), lo), hi), 2)

    def anchors(self):
        d = self.d
        for n, note in enumerate(d.get("notes", [])):
            yield f"note{n}", note["at"]
        for n, item in enumerate(d.get("items", [])):
            yield f"item{n}", item["at"]
        for n, step in enumerate(d.get("steps", [])):
            yield f"step{n}", step["at"]
        if d.get("h1_at"):
            yield "h1", d["h1_at"]
        for n, p in enumerate(self.d.get("paste", [])):
            if p.get("at"):
                yield f"paste{n}", p["at"]

    def notes_html(self, pad):
        return [f'{pad}<div id="{self.id}-n{n}" class="note">{markup(note["text"])}</div>'
                for n, note in enumerate(self.d.get("notes", []))]

    def html(self, total_questions):
        d, sid = self.d, self.id
        hidden = "" if self.i == 0 else " opacity: 0;"
        photo = " with-photo" if d.get("image") else (" with-device" if d.get("video") else
                (" with-gfx" if d.get("graphics") or d.get("paste") else ""))
        out = [f'      <div id="{sid}" class="scene{photo}" style="z-index: {self.i + 1};{hidden}">']
        if d.get("image"):
            # full-bleed photo, dark scrim from the left so the text column reads
            out.append(f'        <div id="{sid}-ph" class="photo" data-layout-allow-overflow>'
                       f'<img src="{esc(d["image"])}" alt="" /></div>')
            out.append('        <div class="photo-scrim"></div>')
        else:
            out.append('        <div class="lines"></div>')
        if d.get("ghost"):
            out.append(f'        <div id="{sid}-g" class="ghost" data-layout-allow-overflow '
                       f'style="left: {d.get("ghost_x", 1100)}px; top: {d.get("ghost_y", 60)}px">'
                       f'{esc(d["ghost"])}</div>')
        eyebrow = d.get("eyebrow")
        if d["type"] == "question":
            eyebrow = f'Pregunta {d["n"]} de {total_questions}'
        if eyebrow:
            out.append(f'        <div id="{sid}-e" class="eyebrow">{esc(eyebrow)}</div>')
            out.append(f'        <div id="{sid}-r" class="rule"></div>')

        kind = d["type"]
        if kind == "question":
            out.append(f'        <div id="{sid}-q" class="qnum">{d["n"]:02d}</div>')
            out.append('        <div class="qcol">')
            out.append(f'          <div id="{sid}-h" class="h1">{markup(d["h1"])}</div>')
            out += self.notes_html("          ")
            out.append('        </div>')
            bars = "".join(
                f'<i class="{"now" if k == d["n"] else "done" if k < d["n"] else ""}"></i>'
                for k in range(1, total_questions + 1))
            out.append(f'        <div id="{sid}-rail" class="rail">{bars}</div>')
        elif kind == "steps":
            out.append(f'        <div class="col" style="top: {d.get("y", 250)}px">'
                       f'<div id="{sid}-h" class="h1">{markup(d["h1"])}</div></div>')
            cols = len(d["steps"])
            out.append(f'        <div class="steps" style="grid-template-columns: repeat({cols}, 1fr)">')
            for n, step in enumerate(d["steps"]):
                out.append(f'          <div id="{sid}-p{n}" class="step"><div class="k">{n + 1:02d}</div>'
                           f'<div class="t">{markup(step["text"])}</div></div>')
            out.append('        </div>')
            if d.get("notes"):
                out.append('        <div class="col steps-note">')
                out += self.notes_html("          ")
                out.append('        </div>')
        else:
            giant = " giant" if kind in ("closing",) or d.get("giant") else ""
            out.append(f'        <div class="col" style="top: {d.get("y", 250)}px">')
            out.append(f'          <div id="{sid}-h" class="h1{giant}">{markup(d["h1"])}</div>')
            for n, item in enumerate(d.get("items", [])):
                out.append(f'          <div id="{sid}-i{n}" class="item"><span class="mark"></span>'
                           f'<span class="text">{markup(item["text"])}</span></div>')
            out += self.notes_html("          ")
            out.append('        </div>')
        if d.get("video"):
            v = d["video"]
            x, y, w, h = v["box"]
            start = self.start if self.i == 0 else round(self.start - TRANS, 2)
            out.append(f'        <div id="{sid}-dev" class="device" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px;">')
            # the clip is shown whole (a square source would lose words if cropped to fill)
            out.append(f'          <div class="device-screen"><video id="{sid}-v" src="{esc(v["src"])}" '
                       f'data-start="{start:.2f}" data-duration="{round(self.end - start + 0.05, 2)}" '
                       f'data-media-start="{start:.2f}" data-track-index="{v["_track"]}" muted playsinline></video></div>')
            out.append('          <div class="device-notch"></div>')
            out.append('        </div>')
        for n, g in enumerate(d.get("graphics", [])):
            x, y, w, h = g["box"]
            variables = dict(g.get("vars", {}))
            if g.get("cues"):
                variables["cues"] = ",".join(str(c) for c in g["_cues"])
            for var, ref in g.get("cue_vars", {}).items():      # e.g. swap_at: cue 0, or [cue, offset]
                index, offset = (ref, 0.0) if isinstance(ref, int) else ref
                variables[var] = round(g["_cues"][index] + offset, 2)
            comp_id = g.get("id", Path(g["src"]).stem)     # must match the mounted composition's id
            out.append(f'        <div id="{sid}-gfx{n}" class="gfx" data-composition-id="{comp_id}" data-composition-src="{g["src"]}" '
                       f'data-start="{g["_start"]}" data-duration="{round(self.end - g["_start"], 2)}" '
                       f'data-track-index="{g["_track"]}" '
                       f"data-variable-values='{esc(json.dumps(variables, ensure_ascii=False))}' "
                       f'style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; '
                       f'{GFX_TOKENS} {"".join(f"--{k}: {v}; " for k, v in g.get("tokens", {}).items())}'
                       f'{f"transform: scale({g[chr(115) + chr(99) + chr(97) + chr(108) + chr(101)]}); transform-origin: center;" if g.get("scale") else ""}"></div>')
        for n, p in enumerate(d.get("paste", [])):
            x, y, w, h = p["box"]
            snippet = re.sub(r"<!--.*?-->", "", (self.base / p["file"]).read_text(encoding="utf-8"), flags=re.S)
            for old_text, new_text in p.get("replace", {}).items():
                snippet = snippet.replace(old_text, new_text)
            out.append(f'        <div id="{sid}-paste{n}" class="gfx-paste" style="position: absolute; left: {x}px; top: {y}px; '
                       f'width: {w}px; height: {h}px; display: grid; place-items: center;">'
                       f'<div style="transform: scale({p.get("scale", 1)});">{snippet}</div></div>')
            if p.get("css"):
                out.append(f'        <style>{p["css"].replace("SCOPE", f"#{sid}-paste{n}")}</style>')
        if d.get("cursor"):
            out.append(f'        <div id="{sid}-cursor">{CURSOR_SNIPPET}</div>')
        out.append('      </div>')
        return "\n".join(out)

    def entrances(self):
        d, sid, s, t = self.d, self.id, self.start, []
        dur = self.end - s
        if d.get("image"):
            # the photo never sits flat: slow push-in across the whole scene
            t.append(f'tl.fromTo("#{sid}-ph", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {dur:.2f}, ease: "none" }}, {s:.2f});')
        if d.get("video"):
            t.append(f'tl.from("#{sid}-dev", {{ opacity: 0, y: 40, scale: 0.97, duration: 0.7, ease: "power3.out" }}, {s + 0.1:.2f});')
            # the drift starts once the entrance has landed, so the two tweens never overlap
            t.append(f'tl.fromTo("#{sid}-dev", {{ y: 0 }}, {{ y: -18, duration: {max(dur - 0.9, 0.5):.2f}, ease: "none" }}, {s + 0.9:.2f});')
        if d.get("ghost"):
            t.append(f'tl.fromTo("#{sid}-g", {{ opacity: 0, x: 0 }}, {{ opacity: 0.07, x: -140, duration: {dur:.2f}, ease: "none" }}, {s:.2f});')
        if self.d["type"] == "question" or d.get("eyebrow"):
            t.append(f'tl.from("#{sid}-e", {{ opacity: 0, y: 18, duration: 0.5, ease: "power2.out" }}, {s + 0.12:.2f});')
            t.append(f'tl.from("#{sid}-r", {{ scaleX: 0, duration: 0.8, ease: "power3.out" }}, {s + 0.18:.2f});')
        h1_t = self.times.get("h1", s + 0.28)
        if d["type"] == "question":
            t.append(f'tl.from("#{sid}-q", {{ opacity: 0, x: -60, duration: 0.8, ease: "expo.out" }}, {s + 0.2:.2f});')
            t.append(f'tl.from("#{sid}-rail i", {{ scaleX: 0, transformOrigin: "left center", duration: 0.4, stagger: 0.03, ease: "power2.out" }}, {s + 0.35:.2f});')
            # slow drift so a long question never sits frozen
            t.append(f'tl.fromTo("#{sid}-q", {{ y: 0 }}, {{ y: -36, duration: {dur:.2f}, ease: "none" }}, {s:.2f});')
        t.append(f'tl.from("#{sid}-h", {{ opacity: 0, y: 56, duration: 0.85, ease: "power3.out" }}, {h1_t:.2f});')
        for n, _ in enumerate(d.get("items", [])):
            t.append(f'tl.from("#{sid}-i{n}", {{ opacity: 0, x: -48, duration: 0.55, ease: "{EASES[n % 4]}" }}, {self.times[f"item{n}"]:.2f});')
        for n, _ in enumerate(d.get("steps", [])):
            t.append(f'tl.from("#{sid}-p{n}", {{ opacity: 0, y: 40, duration: 0.55, ease: "{EASES[n % 4]}" }}, {self.times[f"step{n}"]:.2f});')
        for n, _ in enumerate(d.get("notes", [])):
            t.append(f'tl.from("#{sid}-n{n}", {{ opacity: 0, y: 26, duration: 0.6, ease: "expo.out" }}, {self.times[f"note{n}"]:.2f});')
        for n, p in enumerate(d.get("paste", [])):
            base_t = self.times.get(f"paste{n}", s + 0.4)
            for method, selector, *args in p.get("tl", []):
                offset = args[-1]
                params = ", ".join(json.dumps(a) for a in args[:-1])
                t.append(f'tl.{method}("#{sid}-paste{n} {selector}", {params}, {base_t + offset:.2f});')
        cursor = d.get("cursor")
        if cursor:
            c = f"#{sid}-cursor .hf-simulated-cursor"
            (x0, y0), (x1, y1) = cursor["from"], cursor["to"]
            t.append(f'tl.set("{c}", {{ "--hf-cursor-x": "{x0}px", "--hf-cursor-y": "{y0}px" }}, {s:.2f});')
            t.append(f'tl.from("{c}", {{ opacity: 0, duration: 0.3, ease: "power1.out" }}, {cursor["_move_at"]:.2f});')
            t.append(f'tl.to("{c}", {{ "--hf-cursor-x": "{x1}px", "--hf-cursor-y": "{y1}px", duration: 0.9, ease: "power2.inOut" }}, {cursor["_move_at"]:.2f});')
            t.append(f'tl.fromTo("#{sid}-cursor .hf-simulated-cursor-pulse", {{ opacity: 0.85, scale: 0.2 }}, {{ opacity: 0, scale: 2.4, duration: 0.45, ease: "power2.out" }}, {cursor["_click_at"]:.2f});')
        return t


def transition(name, old, new, T):
    o, n = f"#{old}", f"#{new}"
    if name == "push":
        return [f'tl.to("{o}", {{ x: -{WIDTH}, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ x: {WIDTH}, opacity: 1 }}, {{ x: 0, opacity: 1, duration: {TRANS}, ease: "power3.inOut" }}, {T:.2f});']
    if name == "focus":
        return [f'tl.to("{o}", {{ filter: "blur(15px)", duration: {TRANS}, ease: "power1.in" }}, {T:.2f});',
                f'tl.to("{o}", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {T + 0.25:.2f});',
                f'tl.fromTo("{n}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, {T + 0.25:.2f});']
    if name == "blur":
        return [f'tl.to("{o}", {{ filter: "blur(10px)", scale: 1.03, opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ filter: "blur(10px)", scale: 0.97, opacity: 0 }}, {{ filter: "blur(0px)", scale: 1, opacity: 1, duration: {TRANS - 0.1:.2f}, ease: "power2.inOut" }}, {T + 0.1:.2f});']
    if name == "squeeze":
        return [f'tl.to("{o}", {{ scaleX: 0, transformOrigin: "left center", duration: 0.42, ease: "power3.inOut" }}, {T:.2f});',
                f'tl.fromTo("{n}", {{ scaleX: 0, transformOrigin: "right center", opacity: 1 }}, {{ scaleX: 1, opacity: 1, duration: 0.42, ease: "power3.inOut" }}, {T + 0.06:.2f});',
                f'tl.set("{o}", {{ opacity: 0 }}, {T + TRANS:.2f});']
    return [f'tl.to("{o}", {{ opacity: 0, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});',
            f'tl.fromTo("{n}", {{ opacity: 0 }}, {{ opacity: 1, duration: {TRANS}, ease: "power2.inOut" }}, {T:.2f});']


# catalog blocks and components are themed through these contract tokens.
# The plan can override any of them with "tokens", so a palette change reaches
# the mounted components too, not only the stylesheet.
DEFAULT_TOKENS = {
    "brand": "#c9a227", "accent": "#c9a227", "accent-2": "#a88a2a", "surface": "#1c1f25",
    "bg": "transparent", "fg": "#e8e4dc", "muted": "#b3aea4", "border": "rgba(201,162,39,0.35)",
    "radius": "1.2cqmin", "font-display": "'League Gothic', sans-serif",
    "font-body": "'Source Code Pro', monospace", "hf-ui-accent": "#c9a227",
}
GFX_TOKENS = " ".join(f"--{k}: {v};" for k, v in DEFAULT_TOKENS.items())
CURSOR_SNIPPET = ""


def load_cursor(project):
    """The catalog's simulated-cursor is a paste-in component: markup, style and script."""
    global CURSOR_SNIPPET
    src = Path(project) / "compositions" / "components" / "simulated-cursor.html"
    if src.exists():
        text = src.read_text(encoding="utf-8")
        CURSOR_SNIPPET = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()


def build(plan, dest, css, base):
    global WIDTH, HEIGHT, GFX_TOKENS
    GFX_TOKENS = " ".join(f"--{k}: {v};" for k, v in {**DEFAULT_TOKENS, **plan.get("tokens", {})}.items())
    # "orientation": "portrait" makes a 1080x1920 short; pair it with a portrait stylesheet
    WIDTH, HEIGHT = (1080, 1920) if plan.get("orientation") == "portrait" else (1920, 1080)
    dest = Path(dest)
    load_cursor(dest)
    Scene.base = dest
    (dest / "assets" / "audio").mkdir(parents=True, exist_ok=True)
    transcript = Transcript(base / plan["transcript"])
    voice = dest / "assets" / "audio" / "voice.wav"
    source_audio = base / plan["audio"]
    voice_dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
         str(source_audio)], capture_output=True, text=True).stdout)
    fade_at = transcript.tokens[-1][1] + 1.2
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(source_audio), "-af",
                    f"afade=t=out:st={fade_at:.2f}:d={max(voice_dur - fade_at, 0.3):.2f},"
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-y", str(voice)], check=True)
    total = round(voice_dur + TAIL, 2)

    scenes, after = [], 0.0
    for i, data in enumerate(plan["scenes"]):
        if i == 0:
            start = 0.0
        elif "start" in data:      # known boundary, e.g. from a narration timing file
            start = round(float(data["start"]), 2)
        else:
            start = round(transcript.find(data["at"], after), 2)
        scenes.append(Scene(i, data, start))
        after = start + 0.5
    for i, sc in enumerate(scenes):
        sc.end = scenes[i + 1].start if i + 1 < len(scenes) else total
        sc.resolve(transcript)

    track = 20
    for sc in scenes:
        if sc.d.get("video"):
            sc.d["video"]["_track"] = track
            track += 1
        for g in sc.d.get("graphics", []):
            g["_track"] = track
            track += 1
    slots = []
    for sc in scenes:
        for name, file in sc.d.get("slots", {}).items():
            slots.append(f'      <template data-slot="{name}">{(base / file).read_text(encoding="utf-8")}</template>')
    questions = sum(1 for s in plan["scenes"] if s["type"] == "question")
    body = "\n".join(s.html(questions) for s in scenes)
    lines = []
    for i, sc in enumerate(scenes):
        lines.append(f"      /* --- {sc.id} · {sc.start:.2f} -> {sc.end:.2f} --- */")
        lines += [f"      {x}" for x in sc.entrances()]
        if i + 1 < len(scenes):
            name = TRANSITIONS[i % len(TRANSITIONS)]
            lines += [f"      {x}" for x in transition(name, sc.id, scenes[i + 1].id, sc.end - TRANS)]
    lines.append(f'      tl.to("#cover", {{ opacity: 1, duration: 0.8, ease: "power2.in" }}, {total - 0.9:.2f});')

    html = f'''<!doctype html>
<html lang="es" data-resolution="{"portrait" if HEIGHT > WIDTH else "landscape"}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={WIDTH}, height={HEIGHT}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
{css}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{WIDTH}" data-height="{HEIGHT}">
{body}
{chr(10).join(slots)}
      <div id="cover"></div>
      <audio id="voice" src="assets/audio/voice.wav" data-start="0" data-duration="{voice_dur:.2f}" data-track-index="9" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      var tl = gsap.timeline({{ paused: true }});

{chr(10).join(lines)}

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    (dest / "index.html").write_text(html, encoding="utf-8")
    (dest / "hyperframes.json").write_text(json.dumps({
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "paths": {"blocks": "compositions", "components": "compositions/components",
                  "assets": "assets"}}, indent=2) + "\n", encoding="utf-8")
    (dest / "meta.json").write_text(json.dumps(
        {"id": plan["slug"], "name": plan["title"]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    for s in scenes:
        print(f"  {s.id:4} {s.start:7.2f} -> {s.end:7.2f}  {s.d['type']:9} {s.d['h1'][:50]}")
    return total, len(scenes)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    plan_path = Path(sys.argv[1])
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    css = (Path(__file__).parent.parent / "plantilla" / plan.get("style", "strategy-wide.css")).read_text(encoding="utf-8")
    css = "\n".join("      " + l if l.strip() else l for l in css.splitlines())
    total, count = build(plan, sys.argv[2], css, plan_path.parent)
    print(f"{plan['slug']}: {count} scenes · {total}s -> {sys.argv[2]}")
