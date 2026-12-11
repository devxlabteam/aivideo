#!/usr/bin/env python3
"""Build a full-length 16:9 video in the "teal" style from a long recording.

The voice is the recording's own audio. Scenes are panels of a business-plan
template (two teals, a panel grey, circles with a white ring as photo frames,
stacked colour bars) and carry the source footage, Pexels clips and motion
graphics. Times are never typed: every scene starts at a `from` phrase and every
element appears at an `at` phrase, both looked up in the word-level transcript.

    python3 teal_video.py <plan.json> <project-dir>

Plan keys: slug, title, source (the original video), transcript, silences,
start / end (seconds of the original that the video covers), clips
({name: {"src", "in"}} Pexels files), map (paths.json from map_paths.mjs), scenes.
Scene types: title, verse, names, card, timeline, count, ruler, stack,
statement, grid, map, closing. Markup in plan text: *accent* and | for a line
break. Nothing else.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1920, 1080
PAD = 0.35            # media starts this much before its scene, under the wipe
EASE_IN = "power3.out"


def esc(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def markup(text):
    parts = esc(text).split("*")
    html = "".join(p if i % 2 == 0 else f'<span class="teal">{p}</span>' for i, p in enumerate(parts))
    return html.replace("|", "<br>")


def norm(word):
    word = unicodedata.normalize("NFD", word.lower())
    word = "".join(c for c in word if unicodedata.category(c) != "Mn")
    return re.sub(r"[^\w]", "", word)


class Transcript:
    def __init__(self, path):
        words = json.loads(Path(path).read_text(encoding="utf-8"))
        self.tokens = [(norm(w["text"]), float(w["start"])) for w in words if norm(w["text"])]

    def find(self, phrase, after, label=""):
        target = [norm(p) for p in phrase.split() if norm(p)]
        n = len(target)
        for i in range(len(self.tokens) - n + 1):
            if self.tokens[i][1] < after - 0.01:
                continue
            if [t for t, _ in self.tokens[i:i + n]] == target:
                return self.tokens[i][1]
        # Whisper may spell it differently: fall back to its longest words, nearest first
        for word in sorted((w for w in target if len(w) >= 4), key=len, reverse=True):
            for tok, start in self.tokens:
                if after - 0.01 <= start <= after + 30 and (tok == word or tok.startswith(word[:5])):
                    print(f'  note {label}: "{phrase}" not found, anchored on "{tok}" at {start:.2f}')
                    return start
        print(f'  MISSING {label}: "{phrase}" after {after:.2f}s')
        return after + 1.0


class Silences:
    def __init__(self, path):
        self.spans = [tuple(map(float, line.split())) for line in Path(path).read_text().splitlines() if line.strip()]

    def boundary(self, t):
        """Cut point for a scene whose first word starts at t: inside the pause before it."""
        best = None
        for s0, s1 in self.spans:
            if t - 1.6 <= s1 <= t + 0.2:
                best = (s0, s1)
        if best:
            s0, s1 = best
            return max(s0, s1 - 0.45) if s1 - s0 > 0.9 else (s0 + s1) / 2
        return t - 0.15


# ---------------------------------------------------------------- media

def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(path)], capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def encode(args, dest):
    if dest.exists() or os.environ.get("DRY"):      # DRY=1: resolve times only
        return
    # a keyframe every second: the renderer seeks into each clip, and a sparse GOP
    # makes every seek decode seconds of video (a 19 min render took 2 h)
    subprocess.run(["ffmpeg", "-v", "error", *args, "-an", "-c:v", "libx264", "-crf", "20", "-preset", "fast",
                    "-g", "30", "-keyint_min", "30",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-pix_fmt", "yuv420p", "-r", "30", "-y", str(dest)], check=True)


class Media:
    """Cuts each scene's footage to the exact length it is on screen, once."""

    def __init__(self, plan, project):
        self.plan, self.dir = plan, project / "assets" / "video"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.durations = {}

    def clip(self, name, need, width, seed_in=0.0):
        spec = self.plan["clips"][name]
        src = ROOT / spec["src"]
        if src not in self.durations:
            self.durations[src] = probe_duration(src)
            # one HDR clip (HLG or PQ) switches the whole render to the layered HDR
            # compositor: washed colours, stale layers and a 10x slower render
            transfer = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=color_transfer", "-of", "csv=p=0", str(src)],
                                      capture_output=True, text=True).stdout.strip()
            if transfer in ("arib-std-b67", "smpte2084"):
                raise SystemExit(f"{name}: {src.name} is HDR ({transfer}). Replace it with an SDR clip.")
        have = self.durations[src] - spec.get("in", 0) - 0.1
        start = spec.get("in", 0)
        key = hashlib.md5(f"{name}{need:.2f}{width}{start}".encode()).hexdigest()[:8]
        dest = self.dir / f"{name}-{key}.mp4"
        scale = f"scale={width}:-2"
        if have >= need:
            encode(["-ss", f"{start:.2f}", "-i", str(src), "-t", f"{need:.2f}", "-vf", f"{scale},fps=30"], dest)
        elif have * 2.4 >= need:
            factor = need / have
            encode(["-ss", f"{start:.2f}", "-i", str(src), "-t", f"{have:.2f}",
                    "-vf", f"setpts={factor:.4f}*PTS,{scale},fps=30", "-t", f"{need:.2f}"], dest)
        else:
            # forward and back, slowed, repeated: a slow drift never shows the seam
            factor = 1.6
            loop = have * 2 * factor
            reps = int(need / loop) + 1
            encode(["-ss", f"{start:.2f}", "-t", f"{have:.2f}", "-i", str(src),
                    "-filter_complex",
                    f"[0:v]{scale},setpts={factor}*PTS,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[l];"
                    f"[l]loop=loop={reps}:size=32767,fps=30[o]", "-map", "[o]", "-t", f"{need:.2f}"], dest)
        return f"assets/video/{dest.name}"

    def screen(self, t0, t1, crop=None, width=1280):
        """The screen recording over the same seconds, optionally zoomed into a region."""
        src = ROOT / self.plan["source"]
        a = max(t0 + self.plan["start"], 0)
        dur = t1 - t0
        box = "-".join(str(c) for c in crop) if crop else "full"
        dest = self.dir / f"pantalla-{a:07.2f}-{dur:.2f}-{box}.mp4"
        vf = f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else ""
        encode(["-ss", f"{a:.2f}", "-i", str(src), "-t", f"{dur:.2f}",
                "-vf", f"{vf}scale={width}:-2:flags=lanczos,fps=30"], dest)
        return f"assets/video/{dest.name}"

    def bible(self, t0, t1):
        """The source footage over the same seconds, square, cropped above its burned captions."""
        src = ROOT / self.plan["source"]
        a = max(t0 + self.plan["start"], 0)
        dur = t1 - t0
        crop = self.plan.get("bible_crop", "crop=478:478:0:30")
        dest = self.dir / f"biblia-{a:07.2f}-{dur:.2f}.mp4"
        encode(["-ss", f"{a:.2f}", "-i", str(src), "-t", f"{dur:.2f}",
                "-vf", f"{crop},scale=640:640:flags=lanczos,fps=30"], dest)
        return f"assets/video/{dest.name}"


# ---------------------------------------------------------------- scenes

class Scene:
    def __init__(self, i, d):
        self.i, self.d = i, d
        self.id = f"s{i + 1}"
        self.start = self.end = None
        self.t = {}           # anchor key -> composition time
        self.bg, self.over, self.media = [], [], []
        self.anims = []       # (func, selector, time, *args)

    # time helpers. Lists read in spoken order: each phrase is searched after the
    # previous one, so a phrase that repeats ("conforme a las Escrituras") lands on
    # the right occurrence.
    last_raw = None

    def at(self, key, phrase, tr, offset, after=None):
        lo, hi = self.start + 0.35, self.end - 0.55
        base = self.start + offset - 0.4
        if after is not None:
            base = max(base, after)
        raw = tr.find(phrase, base, f"{self.id}/{key}")
        self.last_raw = raw
        t = raw - offset
        if t > self.end + 0.2:
            print(f"  warning {self.id} ({self.d['type']}): '{phrase}' at {t:.2f} is after scene end {self.end:.2f}")
        return round(min(max(t, lo), hi), 2)

    def seq(self):
        self.last_raw = None

    def when(self, item, key, tr, offset, default, seq=False):
        if isinstance(item, dict) and item.get("at"):
            after = self.last_raw + 0.01 if seq and self.last_raw is not None else None
            return self.at(key, item["at"], tr, offset, after)
        return round(min(self.start + default, self.end - 0.55), 2)

    def a(self, *spec):
        self.anims.append(spec)

    def add_media(self, media, box, round_=False, kind="panel", reveal=None, t0=None, t1=None, width=None):
        """box = (x, y, w, h). Footage container carries no time; the video does."""
        n = len(self.media)
        fid = f"{self.id}-f{n}"
        t0 = self.start - PAD if t0 is None else t0
        t1 = self.end + PAD if t1 is None else t1
        need = round(t1 - t0, 2)
        spec = self.d.get("media") if media is None else media
        if spec.get("screen"):
            src = self.media_lib.screen(t0, t1, spec.get("crop"), width or 1280)
        elif spec.get("bible"):
            src = self.media_lib.bible(t0, t1)
        else:
            src = self.media_lib.clip(spec["clip"], need, 1920 if box[2] > 1100 else 1280)
        cls = "footage round" if round_ else "footage"
        x, y, w, h = box
        self.media.append(
            f'      <div id="{fid}" class="{cls}" style="left: {x}px; top: {y}px; width: {w}px; height: {h}px">\n'
            f'        <div class="drift" data-layout-allow-overflow id="{fid}-d"><video id="{fid}-v" src="{src}" '
            f'data-start="{t0:.2f}" data-duration="{need:.2f}" data-hf-media-start-basis="local" muted playsinline></video></div>\n'
            f'      </div>')
        drift = (1.0, 1.08) if n % 2 == 0 else (1.08, 1.0)
        self.a("drift", f"#{fid}-d", t0, need, *drift)
        if round_:
            self.a("circle", f"#{fid}", self.start + 0.5)
        elif reveal is not None:
            self.a("reveal", f"#{fid}", reveal)
        return fid


def eyebrow(sc, text, style="", sel_t=0.2, color=None):
    extra = f"; color: {color}" if color else ""
    sc.over.append(f'        <div id="{sc.id}-eye" class="abs eyebrow" style="{style}{extra}">{markup(text)}</div>')
    sc.a("rise", f"#{sc.id}-eye", sc.start + sel_t)


def notes(sc, items, x, y, w, tr, off, size=30, first=1.2, gap=None):
    """Paragraphs stacked in a column, each appearing at its own phrase."""
    html = [f'        <div class="abs" style="left: {x}px; top: {y}px; width: {w}px">']
    sc.seq()
    for n, it in enumerate(items):
        t = sc.when(it, f"note{n}", tr, off, first + n * 1.5, seq=True)
        cls = "box" if it.get("box") else "note"
        html.append(f'          <div id="{sc.id}-n{n}" class="{cls}" style="font-size: {size}px">{markup(it["text"])}</div>')
        sc.a("slide" if cls == "box" else "rise", f"#{sc.id}-n{n}", t)
    html.append('        </div>')
    sc.over += html


def checklist(sc, items, x, y, w, tr, off, size=32):
    """Lista con casilla marcada a la izquierda de cada linea; cada fila entra en su frase."""
    html = [f'        <div class="abs" style="left: {x}px; top: {y}px; width: {w}px">']
    sc.seq()
    for n, it in enumerate(items):
        t = sc.when(it, f"chk{n}", tr, off, 1.0 + n * 1.1, seq=True)
        rowcls = "check row-box" if it.get("box") else "check"
        html.append(
            f'          <div id="{sc.id}-chk{n}" class="{rowcls}" style="font-size: {size}px">'
            f'<span class="bx">&#10003;</span><span class="tx">{markup(it["text"])}</span></div>')
        sc.a("rise", f"#{sc.id}-chk{n}", t)
    html.append('        </div>')
    sc.over += html


def miniflow(sc, spec, x, y, tr, off):
    """Pasos como nodos pequenos unidos por flechas, bajo el texto. nodes=N;
    end=\"star\" cierra con una estrella (la meta); loop=true: dos nodos con ida y vuelta."""
    n = spec["nodes"]
    D, G = 58, 78
    loop = spec.get("loop") and n == 2
    xs = [x, x + 300] if loop else [x + k * (D + G) for k in range(n)]
    sc.seq()
    for k in range(n):
        t = sc.when({}, f"pn{k}", tr, off, 1.4 + k * 0.5, seq=True)
        goal = spec.get("goal") and k == n - 1 and not spec.get("end")
        cls = "pnode goal" if goal else "pnode"
        sc.over.append(f'        <div id="{sc.id}-pn{k}" class="abs {cls}" style="left: {xs[k]}px; top: {y}px">{k + 1}</div>')
        sc.a("pop", f"#{sc.id}-pn{k}", t)
        if k and not loop:
            ax = xs[k - 1] + D
            sc.over.append(f'        <div id="{sc.id}-pa{k}" class="abs parrow" style="left: {ax}px; top: {y}px; width: {G}px; height: {D}px">&#8594;</div>')
            sc.a("fade", f"#{sc.id}-pa{k}", t - 0.1)
    if loop:
        gx, gw = x + D, 300 - D
        t = sc.when({}, "plp", tr, off, 2.0, seq=True)
        sc.over.append(f'        <div id="{sc.id}-plr" class="abs parrow" style="left: {gx}px; top: {y - 4}px; width: {gw}px; height: 34px">&#8594;</div>')
        sc.over.append(f'        <div id="{sc.id}-pll" class="abs parrow" style="left: {gx}px; top: {y + 30}px; width: {gw}px; height: 34px">&#8592;</div>')
        sc.a("fade", f"#{sc.id}-plr", t)
        sc.a("fade", f"#{sc.id}-pll", t + 0.2)
    if spec.get("end") == "star":
        ax = xs[-1] + D
        sc.over.append(f'        <div id="{sc.id}-pae" class="abs parrow" style="left: {ax}px; top: {y}px; width: {G}px; height: {D}px">&#8594;</div>')
        sx = ax + G
        star = ('<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2l2.9 6.26L22 9.27l-5 4.87'
                'L18.18 22 12 18.56 5.82 22 7 14.14l-5-4.87 7.1-1.01z"/></svg>')
        sc.over.append(f'        <div id="{sc.id}-pstar" class="abs pstar" style="left: {sx}px; top: {y - 8}px; width: 74px; height: 74px">{star}</div>')
        t2 = sc.when({}, "pstar", tr, off, 1.4 + n * 0.5 + 0.3, seq=True)
        sc.a("fade", f"#{sc.id}-pae", t2 - 0.15)
        sc.a("grow", f"#{sc.id}-pstar", t2)


def fit(text, width, factor, top):
    """Font size at which the longest line of `text` fits `width`."""
    lines = re.sub(r"[*]", "", text).split("|")
    return min(top, int(width / (max(len(l) for l in lines) * factor)))


def build_title(sc, tr, off):
    d = sc.d
    sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 1180px; top: 0; width: 740px; height: 1080px; '
                 f'background: linear-gradient(160deg, var(--teal) 0%, var(--teal-mid) 100%)"></div>')
    sc.bg.append(f'        <div id="{sc.id}-ring" class="ring" style="left: 890px; top: 210px; width: 660px; height: 660px"></div>')
    sc.a("panelR", f"#{sc.id}-panel", sc.start + 0.05)
    sc.a("pop", f"#{sc.id}-ring", sc.start + 0.35)
    sc.add_media(None, (920, 240, 600, 600), round_=True)
    size = fit(d["h"], 720, 0.6, 150)
    col = [f'        <div class="abs" style="left: 140px; top: 170px; width: 740px">',
           f'          <div id="{sc.id}-eye" class="eyebrow">{markup(d.get("eyebrow", ""))}</div>',
           f'          <div id="{sc.id}-h" class="h1" data-layout-allow-overlap style="margin-top: 30px; font-size: {size}px">{markup(d["h"])}</div>']
    sc.a("rise", f"#{sc.id}-eye", sc.start + 0.2)
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.45)
    if d.get("sub"):
        col.append(f'          <div id="{sc.id}-sub" class="lead" style="margin-top: 36px; display: flex; align-items: center; gap: 22px">'
                   f'<svg width="80" height="16" viewBox="0 0 80 16"><path d="M0 8 H72 M64 1 L74 8 L64 15" stroke="#242A30" stroke-width="2.5" fill="none"/></svg>'
                   f'<span>{markup(d["sub"])}</span></div>')
        sc.a("rise", f"#{sc.id}-sub", sc.when(d.get("sub_at") and {"at": d["sub_at"]}, "sub", tr, off, 1.6))
    chips = d.get("chips", [])
    if chips:
        col.append('          <div style="margin-top: 44px">' + "".join(
            f'<span id="{sc.id}-c{n}" class="chip{" pale" if n == len(chips) - 1 and n else ""}">{esc(c["text"])}</span>'
            for n, c in enumerate(chips)) + '</div>')
        sc.seq()
        for n, c in enumerate(chips):
            sc.a("grow", f"#{sc.id}-c{n}", sc.when(c, f"chip{n}", tr, off, 2.4 + n, seq=True))
    col.append('        </div>')
    sc.over += col


def verse_lines(sc, lines, x, y, w, tr, off, size):
    html = [f'        <div class="abs" style="left: {x}px; top: {y}px; width: {w}px">']
    sc.seq()
    for n, ln in enumerate(lines):
        t = sc.when(ln, f"l{n}", tr, off, 0.6 + n * 1.2, seq=True)
        if ln.get("hl"):
            html.append(f'          <div id="{sc.id}-l{n}" class="hl" style="font-size: {size}px">{markup(ln["text"])}</div>')
            sc.a("wipeIn", f"#{sc.id}-l{n}", t)
        else:
            html.append(f'          <div id="{sc.id}-l{n}" class="verse" style="font-size: {size}px">{markup(ln["text"])}</div>')
            sc.a("rise", f"#{sc.id}-l{n}", t)
    html.append('        </div>')
    sc.over += html


def verse_size(lines, width):
    """Largest size at which the lines fit in ~740px of column."""
    for size in (50, 46, 42, 38, 34, 30):
        per_line = width / (size * 0.43)
        rows = sum(-(-len(l["text"]) // int(per_line)) for l in lines)
        height = rows * size * 1.28 + sum(size * 0.9 for l in lines if l.get("hl"))
        if height <= 740:
            return size
    return 28


def build_verse(sc, tr, off):
    d = sc.d
    media = d.get("media")
    if media and media.get("bible"):
        sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 0; top: 0; width: 760px; height: 1080px; background: var(--teal)"></div>')
        sc.bg.append(f'        <div id="{sc.id}-ring" class="ring" style="left: 110px; top: 250px; width: 580px; height: 580px"></div>')
        sc.a("panelL", f"#{sc.id}-panel", sc.start + 0.05)
        sc.a("pop", f"#{sc.id}-ring", sc.start + 0.3)
        sc.add_media(None, (130, 270, 540, 540), round_=True)
        eyebrow(sc, d["ref"], "left: 900px; top: 130px")
        verse_lines(sc, d["lines"], 900, 200, 880, tr, off, verse_size(d["lines"], 880))
    elif media:
        sc.add_media(None, (0, 0, 960, 1080))
        if d.get("tag"):
            sc.over.append(f'        <div id="{sc.id}-tag" class="abs chip" style="left: 60px; bottom: 60px; margin: 0">{esc(d["tag"]["text"])}</div>')
            sc.a("pop", f"#{sc.id}-tag", sc.when(d["tag"], "tag", tr, off, 1.0))
        eyebrow(sc, d["ref"], "left: 1040px; top: 130px")
        verse_lines(sc, d["lines"], 1040, 200, 790, tr, off, verse_size(d["lines"], 790))
    else:
        # no picture: a quotation page, big teal quote mark
        sc.bg.append(f'        <div id="{sc.id}-side" class="abs" style="left: 0; top: 0; width: 120px; height: 1080px; background: var(--panel)"></div>')
        sc.over.append(f'        <div id="{sc.id}-q" class="abs quote-mark">“</div>')
        sc.a("pop", f"#{sc.id}-q", sc.start + 0.25)
        eyebrow(sc, d["ref"], "left: 300px; top: 150px")
        verse_lines(sc, d["lines"], 300, 220, 1320, tr, off, min(verse_size(d["lines"], 1320) + 6, 56))


def build_names(sc, tr, off):
    d = sc.d
    items = d["items"]
    n = len(items)
    size = 320 if n <= 3 else 250
    gap = 180 if n <= 3 else 120
    total = n * size + (n - 1) * gap
    x0 = (W - total) // 2
    eyebrow(sc, d.get("eyebrow", ""), "left: 160px; top: 110px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 160px; top: 150px; width: 1600px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.3)
    sc.seq()
    for k, it in enumerate(items):
        x = x0 + k * (size + gap)
        t = sc.when(it, f"i{k}", tr, off, 0.6 + k * 1.0, seq=True)
        dark = " dark" if k == n - 1 and d.get("last_dark", True) else ""
        fs = min(int(size * 0.19), fit(it["text"], size * 0.74, 0.62, 200))
        sc.over.append(f'        <div id="{sc.id}-i{k}" class="name{dark}" style="left: {x}px; top: 380px; width: {size}px; height: {size}px; font-size: {fs}px">{markup(it["text"])}</div>')
        sc.a("pop", f"#{sc.id}-i{k}", t)
        if it.get("cap"):
            sc.over.append(f'        <div id="{sc.id}-k{k}" class="abs name-cap" style="left: {x - 40}px; top: {380 + size + 40}px; width: {size + 80}px">{markup(it["cap"])}</div>')
            sc.a("rise", f"#{sc.id}-k{k}", t + 0.2)
        if k:
            sym = d.get("sym", "=")
            sc.over.append(f'        <div id="{sc.id}-e{k}" class="abs eq" style="left: {x - gap + gap // 2 - 30}px; top: {380 + size // 2 - 70}px">{esc(sym)}</div>')
            sc.a("pop", f"#{sc.id}-e{k}", t - 0.2)
    if d.get("note"):
        sc.over.append(f'        <div id="{sc.id}-note" class="abs box" style="left: 160px; top: 900px; width: 1600px; font-size: 32px">{markup(d["note"]["text"])}</div>')
        sc.a("slide", f"#{sc.id}-note", sc.when(d["note"], "note", tr, off, 3))


def build_card(sc, tr, off):
    d = sc.d
    lines = d["lines"]
    sc.seq()
    times = [sc.when(ln, f"l{n}", tr, off, 0.5 + n * 2, seq=True) for n, ln in enumerate(lines)]
    # footage: the scene clip, then any line that names its own clip replaces it with a wipe
    switches = [(sc.start - PAD, d["media"])]
    for n, ln in enumerate(lines):
        if ln.get("clip") and n:
            switches.append((times[n] - 0.45, {"clip": ln["clip"]}))
    for k, (t0, m) in enumerate(switches):
        sc.add_media(m, (0, 0, W, H), t0=t0, t1=sc.end + PAD, reveal=None if k == 0 else t0 + 0.05)
    sc.over.append(f'        <div id="{sc.id}-card" class="card">')
    sc.over.append(f'          <div id="{sc.id}-eye" class="eyebrow">{markup(d.get("eyebrow", ""))}</div>')
    for n, ln in enumerate(lines):
        sc.over.append(f'          <div id="{sc.id}-l{n}" class="line">{markup(ln["text"])}</div>')
    sc.over.append('        </div>')
    sc.a("slide", f"#{sc.id}-card", sc.start + 0.25)
    sc.a("rise", f"#{sc.id}-eye", sc.start + 0.45)
    for n, t in enumerate(times):
        sc.a("rise", f"#{sc.id}-l{n}", max(t, sc.start + 0.6))
        if n + 1 < len(times):
            sc.a("leave", f"#{sc.id}-l{n}", times[n + 1] - 0.4)


def build_timeline(sc, tr, off):
    d = sc.d
    nodes = d["nodes"]
    total = max(d.get("slots", len(nodes)), len(nodes))
    eyebrow(sc, d.get("eyebrow", ""), "left: 160px; top: 130px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 160px; top: 170px; width: 1600px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.3)
    sc.bg.append(f'        <div id="{sc.id}-rail" class="rail"></div>')
    sc.a("scaleX", f"#{sc.id}-rail", sc.start + 0.4, 1.3)
    step = 1440 / max(total - 1, 1)
    sc.seq()
    for k in range(total):
        x = round(200 + k * step)
        if k < len(nodes):
            it = nodes[k]
            t = sc.when(it, f"n{k}", tr, off, 0.8 + k * 0.8, seq=True)
            sc.over.append(f'        <div id="{sc.id}-n{k}" class="node on" style="left: {x}px">{k + 1}</div>')
            sc.over.append(f'        <div id="{sc.id}-c{k}" class="abs node-cap" style="left: {x - 90}px">{markup(it["text"])}</div>')
            sc.a("pop", f"#{sc.id}-n{k}", t)
            sc.a("rise", f"#{sc.id}-c{k}", t + 0.15)
        else:
            sc.over.append(f'        <div id="{sc.id}-n{k}" class="node off" style="left: {x}px">?</div>')
            sc.a("pop", f"#{sc.id}-n{k}", sc.start + 1.0 + k * 0.15)


def build_count(sc, tr, off):
    d = sc.d
    if d.get("media") and not d.get("dots"):
        sc.add_media(None, (1000, 0, 920, 1080))
    eyebrow(sc, d.get("eyebrow", ""), "left: 150px; top: 200px")
    if d.get("pre"):
        sc.over.append(f'        <div id="{sc.id}-pre" class="abs lead" data-layout-allow-overlap style="left: 150px; top: 270px; font-size: 44px; color: var(--ink)">{markup(d["pre"])}</div>')
        sc.a("rise", f"#{sc.id}-pre", sc.start + 0.4)
    t = sc.when(d, "num", tr, off, 0.8)
    num = d["number"]
    sc.over.append(f'        <div id="{sc.id}-num" class="abs bignum" data-layout-allow-overlap style="left: 140px; top: 320px">{esc(num)}</div>')
    sc.a("count", f"#{sc.id}-num", t, num)
    if d.get("post"):
        sc.over.append(f'        <div id="{sc.id}-post" class="abs h2" data-layout-allow-overlap style="left: 150px; top: 660px; width: 780px; font-size: 60px">{markup(d["post"])}</div>')
        sc.a("rise", f"#{sc.id}-post", sc.when({"at": d.get("post_at")} if d.get("post_at") else None, "post", tr, off, 1.6) if d.get("post_at") else t + 1.0)
    dots = d.get("dots")
    if dots:
        n, cols = dots["n"], dots.get("cols", 25)
        rows = -(-n // cols)
        cell = min(850 / cols, 680 / rows)
        size = round(cell * 0.65)
        sc.over.append(f'        <div id="{sc.id}-dots" class="abs dots" data-n="{n}" data-cols="{cols}" data-cell="{cell:.2f}" data-size="{size}" '
                       f'style="left: 1000px; top: 190px; width: 850px; height: 680px"></div>')
        sc.a("dots", f"#{sc.id}-dots", sc.when(dots, "dots", tr, off, 2.0), rows, cols)
        if dots.get("grey_at"):
            sc.a("dotsGrey", f"#{sc.id}-dots", sc.at("grey", dots["grey_at"], tr, off), dots.get("grey", 0.13))
        for k, lg in enumerate(dots.get("legend", [])):
            color = "var(--teal)" if k == 0 else "var(--frame)"
            sc.over.append(f'        <div id="{sc.id}-lg{k}" class="abs legend" style="left: {1000 + 440 * k}px; top: 910px"><i style="background: {color}"></i>{markup(lg["text"])}</div>')
            sc.a("rise", f"#{sc.id}-lg{k}", sc.when(lg, f"lg{k}", tr, off, 3 + k))


def build_ruler(sc, tr, off):
    d = sc.d
    if d.get("media"):
        sc.add_media(None, (0, 0, 900, 1080))
    x0 = 1000
    eyebrow(sc, d.get("eyebrow", ""), f"left: {x0}px; top: 120px")
    big = d.get("big")
    if big:
        tb = sc.when(big, "big", tr, off, 0.8)
        sc.over.append(f'        <div id="{sc.id}-big" class="abs" style="left: {x0}px; top: 170px">'
                       f'<div style="position: relative; font-weight: 700; font-size: 190px; line-height: 1.2; color: var(--ink)">{esc(big["text"])}'
                       f'<div id="{sc.id}-strike" class="strike"></div></div>'
                       f'<div id="{sc.id}-bignote" class="lead" style="margin-top: 16px">{markup(big.get("note", ""))}</div></div>')
        sc.a("rise", f"#{sc.id}-big", tb)
        ts = sc.at("strike", big["strike_at"], tr, off) if big.get("strike_at") else tb + 1.2
        sc.a("scaleX", f"#{sc.id}-strike", ts, 0.5)
        sc.a("rise", f"#{sc.id}-bignote", ts + 0.3)
        sc.a("shrink", f"#{sc.id}-big", sc.when(d["ticks"][0], "shrink", tr, off, 3) - 0.15)
    sc.bg.append(f'        <div id="{sc.id}-axis" class="axis" style="left: {x0}px"></div>')
    sc.bg.append(f'        <div id="{sc.id}-span" class="span" style="left: {x0}px"></div>')
    ticks = d["ticks"]
    t_first = sc.when(ticks[0], "t0", tr, off, 1.0)
    sc.a("scaleX", f"#{sc.id}-axis", t_first - 0.15, 0.8)
    for k, tk in enumerate(ticks):
        x = x0 if k == 0 else x0 + 776
        t = sc.when(tk, f"t{k}", tr, off, 1.0 + k)
        sc.bg.append(f'        <div id="{sc.id}-tk{k}" class="tick" style="left: {x}px"></div>')
        align = "" if k == 0 else " text-align: right;"
        cx = x0 if k == 0 else x0 + 440
        sc.over.append(f'        <div id="{sc.id}-tc{k}" class="abs tick-cap" style="left: {cx}px;{align}"><b>{markup(tk["label"])}</b>{markup(tk.get("cap", ""))}</div>')
        sc.a("pop", f"#{sc.id}-tk{k}", t)
        sc.a("rise", f"#{sc.id}-tc{k}", t + 0.1)
    t_span = sc.when(ticks[-1], "span", tr, off, 2.0) + 0.4
    sc.a("scaleX", f"#{sc.id}-span", t_span, 1.3)
    if d.get("gap"):
        sc.over.append(f'        <div id="{sc.id}-gap" class="abs gap" style="left: {x0 + 240}px">{markup(d["gap"])}</div>')
        sc.a("rise", f"#{sc.id}-gap", t_span + 1.0)
    if d.get("box"):
        sc.over.append(f'        <div id="{sc.id}-box" class="abs box" style="left: {x0}px; top: 840px; width: 780px; font-size: 34px">{markup(d["box"]["text"])}</div>')
        sc.a("slide", f"#{sc.id}-box", sc.when(d["box"], "box", tr, off, 4))


def build_stack(sc, tr, off):
    d = sc.d
    sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 0; top: 0; width: 760px; height: 1080px; background: var(--teal)"></div>')
    sc.bg.append(f'        <div id="{sc.id}-ring" class="ring" style="left: 110px; top: 250px; width: 580px; height: 580px"></div>')
    sc.a("panelL", f"#{sc.id}-panel", sc.start + 0.05)
    sc.a("pop", f"#{sc.id}-ring", sc.start + 0.3)
    sc.add_media(None, (130, 270, 540, 540), round_=True)
    eyebrow(sc, d.get("eyebrow", ""), "left: 110px; top: 130px; font-weight: 700", color="var(--paper)")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 900px; top: 70px; width: 900px; font-size: 56px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.4)
    bars = d["bars"]
    hgt = 128 if len(bars) <= 5 else 104
    step = hgt + (16 if len(bars) <= 5 else 12)
    y0 = 200
    colors = ["b1", "b2", "b1", "b2", "b3", "b1", "b2"]
    sc.seq()
    for k, b in enumerate(bars):
        t = sc.when(b, f"b{k}", tr, off, 0.7 + k * 0.25, seq=True)
        sc.over.append(f'        <div id="{sc.id}-b{k}" class="bar {colors[k % len(colors)]}" style="top: {y0 + k * step}px; height: {hgt}px">'
                       f'<span class="num">{k + 1:02d}</span><span class="txt">{markup(b["text"])}</span></div>')
        sc.a("slide", f"#{sc.id}-b{k}", t)


def build_statement(sc, tr, off):
    d = sc.d
    media = d.get("media")
    if media and media.get("bible"):
        sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 1160px; top: 0; width: 760px; height: 1080px; background: var(--panel)"></div>')
        sc.bg.append(f'        <div id="{sc.id}-ring" class="ring" style="left: 1230px; top: 250px; width: 580px; height: 580px"></div>')
        sc.a("panelR", f"#{sc.id}-panel", sc.start + 0.05)
        sc.a("pop", f"#{sc.id}-ring", sc.start + 0.3)
        sc.add_media(None, (1250, 270, 540, 540), round_=True)
        width = 900
    elif media and media.get("screen"):
        window(sc, 960, 280, 880)
        width = 760
    elif media:
        sc.add_media(None, (1000, 0, 920, 1080))
        width = 760
    else:
        # nothing to show: the template's geometry fills the right side
        sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 1300px; top: 0; width: 620px; height: 1080px; background: var(--panel)"></div>')
        sc.bg.append(f'        <div id="{sc.id}-disc" class="abs disc" style="left: 1140px; top: 300px; width: 480px; height: 480px"></div>')
        sc.a("panelR", f"#{sc.id}-panel", sc.start + 0.05)
        sc.a("pop", f"#{sc.id}-disc", sc.start + 0.3)
        if d.get("mark"):
            rows = d["mark"].count("|") + 1
            fs = min(fit(d["mark"], 340, 0.64, 130), int(340 / (rows * 1.1)))
            sc.over.append(f'        <div id="{sc.id}-mark" class="abs mark" style="left: 1140px; top: 300px; width: 480px; height: 480px; font-size: {fs}px">{markup(d["mark"])}</div>')
            sc.a("pop", f"#{sc.id}-mark", sc.when({"at": d["mark_at"]} if d.get("mark_at") else None, "mark", tr, off, 0.6))
        width = 900
    eyebrow(sc, d.get("eyebrow", ""), "left: 150px; top: 150px")
    size = d.get("size", 72 if len(d["h"]) < 50 else 60)
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 150px; top: 200px; width: {width}px; font-size: {size}px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.when({"at": d["h_at"]} if d.get("h_at") else None, "h", tr, off, 0.35))
    rows = -(-len(d["h"].replace("|", "")) // max(int(width / (size * 0.55)), 1)) + d["h"].count("|")
    y = 200 + rows * size * 1.1 + 60
    if d.get("checks"):
        checklist(sc, d["checks"], 150, int(y), min(width, 760), tr, off, size=d.get("checks_size", 32))
    else:
        notes(sc, d.get("notes", []), 150, int(y), width, tr, off, size=34)
    if d.get("flow"):
        miniflow(sc, d["flow"], 150, d["flow"].get("y", 890), tr, off)


def window(sc, x, y, w, chrome=True):
    """A screen recording gets the browser frame; ordinary footage just gets the box."""
    bar = 44 if chrome else 0
    inner = f'<div class="winbar"><i></i><i></i><i></i></div>' if chrome else ""
    sc.bg.append(f'        <div id="{sc.id}-win" class="window" style="left: {x}px; top: {y}px; width: {w}px; height: {round(w * 9 / 16) + bar}px">'
                 f'{inner}</div>')
    sc.a("slide", f"#{sc.id}-win", sc.start + 0.15)
    sc.add_media(None, (x, y + bar, w, round(w * 9 / 16)))


def build_howto(sc, tr, off):
    """Left: numbered steps that appear as they are said. Right: the screen in a window."""
    d = sc.d
    window(sc, 880, 250, 960, chrome=bool(d.get("media", {}).get("screen")))
    eyebrow(sc, d.get("eyebrow", ""), "left: 150px; top: 190px")
    size = fit(d["h"], 660, 0.56, 64)
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 150px; top: 240px; width: 660px; font-size: {size}px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.when({"at": d["h_at"]} if d.get("h_at") else None, "h", tr, off, 0.35))
    rows = d["h"].count("|") + 1
    y0 = 240 + int(rows * size * 1.16) + 50
    sc.seq()
    top = y0
    for k, st in enumerate(d["steps"]):
        t = sc.when(st, f"p{k}", tr, off, 1.0 + k * 1.6, seq=True)
        sc.over.append(f'        <div id="{sc.id}-p{k}" class="step" style="left: 150px; top: {top}px; width: 700px">'
                       f'<span class="k">{k + 1:02d}</span><span class="t">{markup(st["text"])}</span></div>')
        sc.a("slide", f"#{sc.id}-p{k}", t)
        lines = -(-len(re.sub(r"[*]", "", st["text"])) // 28)      # 28 chars fit the 616px column
        top += max(96, 40 + lines * 44)


def build_grid(sc, tr, off):
    d = sc.d
    eyebrow(sc, d.get("eyebrow", ""), "left: 160px; top: 110px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 160px; top: 150px; width: 1600px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.3)
    items = d["items"]
    cols = d.get("cols", 4)
    gx, gy, ch = 30, 26, 120
    cw = (1600 - (cols - 1) * gx) // cols
    sc.seq()
    for k, it in enumerate(items):
        r, c = divmod(k, cols)
        x, y = 160 + c * (cw + gx), 330 + r * (ch + gy)
        t = sc.when(it, f"g{k}", tr, off, 0.5 + k * 0.12, seq=True)
        cls = "cell dark" if it.get("dark") else "cell"
        sc.over.append(f'        <div id="{sc.id}-g{k}" class="{cls}" style="left: {x}px; top: {y}px; width: {cw}px; height: {ch}px">{markup(it["text"])}'
                       f'<i id="{sc.id}-x{k}" class="cross"></i></div>')
        sc.a("pop", f"#{sc.id}-g{k}", t)
        if it.get("strike_at"):
            ts = sc.at(f"x{k}", it["strike_at"], tr, off)
            sc.a("strikeCell", f"#{sc.id}-g{k}", ts)
            sc.a("scaleX", f"#{sc.id}-x{k}", ts, 0.45)
    if d.get("note"):
        sc.over.append(f'        <div id="{sc.id}-note" class="abs box" style="left: 160px; top: 900px; width: 1540px; font-size: 32px">{markup(d["note"]["text"])}</div>')
        sc.a("slide", f"#{sc.id}-note", sc.when(d["note"], "note", tr, off, 3))


def build_map(sc, tr, off, geo):
    d = sc.d
    s = 1000 / geo["width"]
    ox, oy = 880, 40
    paths = "".join(f'<path d="{c["d"]}"/>' for c in geo["countries"])
    sc.bg.append(f'        <div class="abs" style="left: {ox}px; top: {oy}px; width: 1000px; height: 1000px">'
                 f'<svg id="{sc.id}-land" class="land" width="1000" height="1000" viewBox="0 0 {geo["width"]} {geo["height"]}">{paths}</svg></div>')
    sc.a("fade", f"#{sc.id}-land", sc.start + 0.1)
    stops = d["stops"]
    pts = [geo["points"][st["point"]] for st in stops]
    route = []
    for k in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[k - 1], pts[k]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = x1 - x0, y1 - y0
        bend = 0.18 if k % 2 else -0.18
        route.append(f'<path id="{sc.id}-r{k}" d="M{x0:.1f} {y0:.1f} Q{mx - dy * bend:.1f} {my + dx * bend:.1f} {x1:.1f} {y1:.1f}" pathLength="1"/>')
    sc.bg.append(f'        <div class="abs" style="left: {ox}px; top: {oy}px; width: 1000px; height: 1000px">'
                 f'<svg class="route" width="1000" height="1000" viewBox="0 0 {geo["width"]} {geo["height"]}">{"".join(route)}</svg></div>')
    seen = {}
    sc.seq()
    for k, st in enumerate(stops):
        t = sc.when(st, f"p{k}", tr, off, 0.6 + k * 1.2, seq=True)
        x, y = pts[k]
        if k:
            sc.a("draw", f"#{sc.id}-r{k}", t - 0.5, 0.6)
        if st["point"] in seen:
            sc.a("pulse", f"#{sc.id}-p{seen[st['point']]}", t)
            continue
        seen[st["point"]] = k
        sc.over.append(f'        <div id="{sc.id}-p{k}" class="pin" style="left: {ox + x * s - 16:.0f}px; top: {oy + y * s - 16:.0f}px"></div>')
        side = st.get("side", "r")
        lx = ox + x * s + (30 if side == "r" else -330)
        align = "left" if side == "r" else "right"
        sc.over.append(f'        <div id="{sc.id}-pl{k}" class="abs pin-label" style="left: {lx:.0f}px; top: {oy + y * s - 24:.0f}px; text-align: {align}">{markup(st["label"])}</div>')
        sc.a("pop", f"#{sc.id}-p{k}", t)
        sc.a("rise", f"#{sc.id}-pl{k}", t + 0.1)
    eyebrow(sc, d.get("eyebrow", ""), "left: 150px; top: 150px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 150px; top: 200px; width: 700px; font-size: 64px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.35)
    notes(sc, d.get("notes", []), 150, 420, 680, tr, off, size=30)


def build_closing(sc, tr, off):
    d = sc.d
    sc.bg.append(f'        <div id="{sc.id}-panel" class="abs" style="left: 0; top: 0; width: 1920px; height: 1080px; '
                 f'background: linear-gradient(160deg, var(--teal) 0%, var(--teal-mid) 100%)"></div>')
    sc.a("fade", f"#{sc.id}-panel", sc.start + 0.05)
    sc.over.append(f'        <div id="{sc.id}-eye" class="abs eyebrow" style="left: 160px; top: 330px; color: var(--paper); font-weight: 700">{markup(d.get("eyebrow", ""))}</div>')
    sc.a("rise", f"#{sc.id}-eye", sc.start + 0.3)
    h_size = d.get("h_size") or fit(d["h"], 1600, 0.6, 110)
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h1" data-layout-allow-overlap style="left: 160px; top: 390px; width: 1600px; color: var(--paper); font-size: {h_size}px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.when({"at": d["h_at"]} if d.get("h_at") else None, "h", tr, off, 0.5))
    if d.get("sub"):
        sc.over.append(f'        <div id="{sc.id}-sub" class="abs lead" style="left: 160px; top: 690px; width: 1500px; color: var(--paper)">{markup(d["sub"])}</div>')
        sc.a("rise", f"#{sc.id}-sub", sc.when({"at": d["sub_at"]} if d.get("sub_at") else None, "sub", tr, off, 1.5))


def build_full(sc, tr, off):
    """Full-bleed screen recording (1920 wide). Optional section chip and lower-third caption."""
    d = sc.d
    sc.add_media(None, (0, 0, W, H), width=1920)
    if d.get("eyebrow"):
        sc.over.append(f'        <div id="{sc.id}-eye" class="abs deck-chip" style="left: 90px; top: 80px">{markup(d["eyebrow"])}</div>')
        sc.a("slide", f"#{sc.id}-eye", sc.start + 0.3)
    if d.get("caption"):
        cap = d["caption"]
        sc.over.append(f'        <div id="{sc.id}-cap" class="abs deck-caption" style="left: 90px; bottom: 90px; width: {d.get("cap_w", 1040)}px">{markup(cap["text"])}</div>')
        sc.a("slide", f"#{sc.id}-cap", sc.when(cap, "cap", tr, off, 1.0))


def build_flow(sc, tr, off):
    """Chips connected by arrows. One centered row when it fits; otherwise it wraps
    into balanced rows laid out as a serpentine (row 0 left-to-right, row 1 right-to-left,
    ...) joined by a down arrow, so nothing runs off the 1920px frame."""
    d = sc.d
    eyebrow(sc, d.get("eyebrow", ""), "left: 160px; top: 180px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 160px; top: 226px; width: 1600px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.3)
    items = d["items"]
    n = len(items)
    widths = [max(210, int(len(re.sub(r"[*|]", "", it["text"])) * 19) + 64) for it in items]
    arrow = 92
    margin = 120
    usable = W - 2 * margin
    total = sum(widths) + arrow * (n - 1)

    def row_w(row):
        return sum(widths[k] for k in row) + arrow * (len(row) - 1)

    # split items into the fewest balanced rows whose every row fits `usable`
    nrows = max(1, -(-total // usable))
    while True:
        per = -(-n // nrows)
        rows = [list(range(i, min(i + per, n))) for i in range(0, n, per)]
        if all(row_w(r) <= usable for r in rows) or nrows >= n:
            break
        nrows += 1
    nrows = len(rows)

    chip_h, row_gap = 96, 74
    block_h = nrows * chip_h + (nrows - 1) * row_gap
    y0 = 560 - block_h // 2

    # left-edge position of every chip; even rows read L->R, odd rows R->L
    pos = {}
    for r, row in enumerate(rows):
        y = y0 + r * (chip_h + row_gap)
        startx = margin + (usable - row_w(row)) // 2
        visual = row if r % 2 == 0 else list(reversed(row))
        xx = startx
        for k in visual:
            pos[k] = (xx, y)
            xx += widths[k] + arrow

    sc.seq()
    for k, it in enumerate(items):
        x, y = pos[k]
        w = widths[k]
        t = sc.when(it, f"c{k}", tr, off, 0.6 + k * 0.7, seq=True)
        hl = " hl" if it.get("hl") else ""
        sc.over.append(f'        <div id="{sc.id}-c{k}" class="abs flow-chip{hl}" style="left: {x}px; top: {y}px; width: {w}px">{markup(it["text"])}</div>')
        sc.a("pop", f"#{sc.id}-c{k}", t)
        if k:
            px, py = pos[k - 1]
            if py == y:
                # same row: horizontal arrow in the gap, pointing the row's direction
                ax = min(px + widths[k - 1], x + w)
                glyph = "&#8594;" if x > px else "&#8592;"
                sc.over.append(f'        <div id="{sc.id}-a{k}" class="abs flow-arrow" style="left: {ax}px; top: {y + 18}px; width: {arrow}px">{glyph}</div>')
            else:
                # row turn: down arrow centred between the two chips
                cx = (px + widths[k - 1] / 2 + x + w / 2) / 2
                ax = int(cx - arrow / 2)
                ay = min(py, y) + chip_h + (row_gap - 60) // 2
                sc.over.append(f'        <div id="{sc.id}-a{k}" class="abs flow-arrow" style="left: {ax}px; top: {ay}px; width: {arrow}px">&#8595;</div>')
            sc.a("fade", f"#{sc.id}-a{k}", t - 0.12)
    if d.get("note"):
        sc.over.append(f'        <div id="{sc.id}-note" class="abs box" style="left: 160px; top: 760px; width: 1600px; font-size: 32px">{markup(d["note"]["text"])}</div>')
        sc.a("slide", f"#{sc.id}-note", sc.when(d["note"], "note", tr, off, 3))


def build_cards(sc, tr, off):
    """A grid of bordered cards with an uppercase violet header and body, as in the module slide."""
    d = sc.d
    eyebrow(sc, d.get("eyebrow", ""), "left: 160px; top: 120px")
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h2" style="left: 160px; top: 164px; width: 1600px; font-size: 58px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.3)
    items = d["items"]
    cols = d.get("cols", 3)
    gx, gy = 28, 24
    cw = (1600 - (cols - 1) * gx) // cols
    rows = -(-len(items) // cols)
    ch = min(320, (770 - (rows - 1) * gy) // max(rows, 1))
    sc.seq()
    for k, it in enumerate(items):
        r, c = divmod(k, cols)
        x, y = 160 + c * (cw + gx), 300 + r * (ch + gy)
        t = sc.when(it, f"c{k}", tr, off, 0.5 + k * 0.22, seq=True)
        cls = "deck-card dark" if it.get("dark") else "deck-card"
        head = f'<div class="deck-card-h">{markup(it["head"])}</div>' if it.get("head") else ""
        sc.over.append(f'        <div id="{sc.id}-c{k}" class="abs {cls}" style="left: {x}px; top: {y}px; width: {cw}px; height: {ch}px">'
                       f'{head}<div class="deck-card-b">{markup(it.get("body", ""))}</div></div>')
        sc.a("rise", f"#{sc.id}-c{k}", t)
    if d.get("note"):
        ny = 300 + rows * (ch + gy) + 6
        sc.over.append(f'        <div id="{sc.id}-note" class="abs box" style="left: 160px; top: {ny}px; width: 1600px; font-size: 30px">{markup(d["note"]["text"])}</div>')
        sc.a("slide", f"#{sc.id}-note", sc.when(d["note"], "note", tr, off, 3))


def build_section(sc, tr, off):
    """A numbered section divider (or cover): kicker + big title + rule + optional sub and chips."""
    d = sc.d
    y0 = 400
    kx = 160
    kick = d.get("kicker")
    if kick and len(kick) <= 4:
        # a short number ("02") sits inline to the left of the title
        sc.over.append(f'        <div id="{sc.id}-k" class="abs deck-kicker" style="left: 160px; top: {y0 + 22}px">{esc(kick)}</div>')
        sc.a("rise", f"#{sc.id}-k", sc.start + 0.2)
        kx = 300
    elif kick:
        # a longer label (brand, section name) rides above the title as an eyebrow
        sc.over.append(f'        <div id="{sc.id}-k" class="abs eyebrow" style="left: 160px; top: {y0 - 54}px">{markup(kick)}</div>')
        sc.a("rise", f"#{sc.id}-k", sc.start + 0.2)
    size = fit(d["h"], 1560 - (kx - 160), 0.54, 110)
    sc.over.append(f'        <div id="{sc.id}-h" class="abs h1" data-layout-allow-overlap style="left: {kx}px; top: {y0}px; width: {1720 - kx}px; font-size: {size}px">{markup(d["h"])}</div>')
    sc.a("rise", f"#{sc.id}-h", sc.start + 0.4)
    rows = d["h"].count("|") + 1
    ry = y0 + int(rows * size * 1.08) + 34
    sc.bg.append(f'        <div id="{sc.id}-rule" class="abs deck-rule" style="left: 160px; top: {ry}px; width: 1600px"></div>')
    sc.a("scaleX", f"#{sc.id}-rule", sc.start + 0.55)
    yy = ry + 40
    if d.get("sub"):
        sc.over.append(f'        <div id="{sc.id}-sub" class="abs lead" style="left: 160px; top: {yy}px; width: 1440px; font-size: 34px">{markup(d["sub"])}</div>')
        sc.a("rise", f"#{sc.id}-sub", sc.when({"at": d.get("sub_at")} if d.get("sub_at") else None, "sub", tr, off, 1.4))
        yy += 96
    if d.get("chips"):
        sc.over.append(f'        <div id="{sc.id}-chips" class="abs" style="left: 160px; top: {yy}px; width: 1600px">'
                       + "".join(f'<span class="chip">{esc(c["text"])}</span>' for c in d["chips"]) + '</div>')
        sc.a("rise", f"#{sc.id}-chips", sc.start + 1.2)


BUILDERS = {"title": build_title, "howto": build_howto, "verse": build_verse, "names": build_names, "card": build_card,
            "timeline": build_timeline, "count": build_count, "ruler": build_ruler, "stack": build_stack,
            "statement": build_statement, "grid": build_grid, "closing": build_closing,
            "full": build_full, "flow": build_flow, "cards": build_cards, "section": build_section}
BG = {"names": "var(--panel)", "grid": "var(--panel)"}


# ---------------------------------------------------------------- page

JS_HELPERS = r"""
        var tl = gsap.timeline({ paused: true });
        var IN = "power3.out";
        var F = {
          rise: function (s, t) { tl.fromTo(s, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.6, ease: IN }, t); },
          pop: function (s, t) { tl.fromTo(s, { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.6)" }, t); },
          grow: function (s, t) { tl.fromTo(s, { scale: 0 }, { scale: 1, duration: 0.45, ease: "back.out(1.8)" }, t); },
          slide: function (s, t) { tl.fromTo(s, { x: 80, opacity: 0 }, { x: 0, opacity: 1, duration: 0.7, ease: "expo.out" }, t); },
          fade: function (s, t) { tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "power1.out" }, t); },
          leave: function (s, t) { tl.to(s, { y: -40, opacity: 0, duration: 0.4, ease: "power2.in" }, t); },
          panelR: function (s, t) { tl.fromTo(s, { xPercent: 100 }, { xPercent: 0, duration: 0.9, ease: "expo.out" }, t); },
          panelL: function (s, t) { tl.fromTo(s, { xPercent: -100 }, { xPercent: 0, duration: 0.8, ease: "expo.out" }, t); },
          circle: function (s, t) { tl.fromTo(s, { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(50% at 50% 50%)", duration: 0.8, ease: "expo.out" }, t); },
          reveal: function (s, t) { tl.fromTo(s, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.6, ease: "power3.inOut" }, t); },
          wipeIn: function (s, t) { tl.fromTo(s, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.9, ease: "power2.out" }, t); },
          drift: function (s, t, d, a, b) { tl.fromTo(s, { scale: a }, { scale: b, duration: d, ease: "none" }, t); },
          scaleX: function (s, t, d) { tl.fromTo(s, { scaleX: 0 }, { scaleX: 1, duration: d || 0.8, ease: "power2.inOut" }, t); },
          shrink: function (s, t) { tl.to(s, { scale: 0.62, opacity: 0.4, transformOrigin: "0 0", duration: 0.7, ease: "power2.inOut" }, t); },
          draw: function (s, t, d) { tl.fromTo(s, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d || 0.8, ease: "power2.inOut" }, t); },
          pulse: function (s, t) { tl.fromTo(s, { scale: 1 }, { scale: 1.5, duration: 0.3, ease: "power2.out", yoyo: true, repeat: 1 }, t); },
          strikeCell: function (s, t) { tl.to(s, { backgroundColor: "#E4E6E7", color: "#6E757C", duration: 0.4 }, t); },
          count: function (s, t, n) {
            var el = document.querySelector(s), target = parseInt(n, 10), o = { v: 0 };
            tl.fromTo(s, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: IN }, t);
            if (isNaN(target)) return;
            tl.fromTo(o, { v: 0 }, { v: target, duration: 1.2, ease: "power2.out",
              onUpdate: function () { el.textContent = Math.round(o.v); } }, t);
          },
          dots: function (s, t, rows, cols) {
            var box = document.querySelector(s), n = +box.dataset.n, cell = +box.dataset.cell, size = +box.dataset.size;
            var list = [];
            for (var i = 0; i < n; i++) {
              var d = document.createElement("div");
              d.className = "dot";
              d.style.cssText = "left:" + (i % cols) * cell + "px;top:" + Math.floor(i / cols) * cell + "px;width:" + size + "px;height:" + size + "px";
              box.appendChild(d); list.push(d);
            }
            tl.fromTo(list, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)",
              stagger: { amount: 0.8, from: "center", grid: [rows, cols] } }, t);
          },
          dotsGrey: function (s, t, frac) {
            var list = [].slice.call(document.querySelectorAll(s + " .dot")).filter(function (_, i) {
              var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) < frac; });
            tl.to(list, { backgroundColor: "#CACACA", duration: 0.5, ease: "power1.out", stagger: { amount: 0.6, from: "random" } }, t);
          }
        };
        /* transition: two template panels sweep the frame; the direction rotates */
        var WIPES = [["xPercent", -101, 101], ["xPercent", 101, -101], ["yPercent", 101, -101]];
        gsap.set(["#wipe-a", "#wipe-b"], { xPercent: -101 });
        function wipe(t, k) {
          var w = WIPES[k % WIPES.length], p = w[0], a = {}, z = {}, b = {};
          a[p] = w[1]; z[p] = 0; b[p] = w[2];
          var other = p === "xPercent" ? "yPercent" : "xPercent";
          a[other] = 0; z[other] = 0; b[other] = 0;
          function v(o, extra) { var r = {}; for (var key in o) r[key] = o[key]; for (var e in extra) r[e] = extra[e]; return r; }
          /* immediateRender belongs in the TO vars: in the FROM vars GSAP ignores it and
             every wipe paints its start state at build time, leaving the bars wherever
             the last one was built */
          var hold = { immediateRender: false };
          tl.fromTo("#wipe-b", v(a), v(z, v(hold, { duration: 0.30, ease: "power2.in" })), t - 0.38);
          tl.fromTo("#wipe-a", v(a), v(z, v(hold, { duration: 0.30, ease: "power2.in" })), t - 0.30);
          tl.fromTo("#wipe-a", v(z), v(b, v(hold, { duration: 0.34, ease: "power2.out" })), t + 0.02);
          tl.fromTo("#wipe-b", v(z), v(b, v(hold, { duration: 0.34, ease: "power2.out" })), t + 0.10);
        }
"""


def main(plan_path, project):
    plan_path, project = Path(plan_path), Path(project)
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    tr = Transcript(ROOT / plan["transcript"])
    sil = Silences(ROOT / plan["silences"])
    off = plan["start"]
    total = round(plan["end"] - off, 2)
    voice_len = round(plan.get("audio_end", plan["end"]) - off, 2)
    geo = json.loads((ROOT / plan["map"]).read_text()) if plan.get("map") else None
    media = Media(plan, project)

    scenes = [Scene(i, d) for i, d in enumerate(plan["scenes"])]
    prev = off
    for sc in scenes:
        if sc.i == 0:
            sc.start = 0.0
            continue
        t = tr.find(sc.d["from"], prev + 0.5, sc.id)
        sc.start = round(sil.boundary(t) - off, 2)
        prev = t
    for a, b in zip(scenes, scenes[1:]):
        a.end = b.start
    scenes[-1].end = total
    for sc in scenes:
        if sc.end - sc.start < 2.0:
            print(f"  warning {sc.id}: only {sc.end - sc.start:.2f}s long")
        sc.media_lib = media
        kind = sc.d["type"]
        if kind == "map":
            build_map(sc, tr, off, geo)
        else:
            BUILDERS[kind](sc, tr, off)

    css = (ROOT / "plantilla" / plan.get("css", "teal-wide.css")).read_text(encoding="utf-8")
    out = ['<!DOCTYPE html>', '<html lang="es" data-resolution="landscape">', '  <head>', '    <meta charset="UTF-8">',
           f'    <meta name="viewport" content="width={W}, height={H}">', f'    <title>{esc(plan["title"])}</title>',
           '    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>',
           '    <style>', css, '    </style>', '  </head>', '  <body>',
           f'    <div id="root" data-composition-id="{plan["slug"]}" data-start="0" data-width="{W}" data-height="{H}" data-duration="{total}">']
    for sc in scenes:
        bg = BG.get(sc.d["type"], "var(--paper)")
        out.append(f'      <!-- {sc.id} · {sc.start:.2f} -> {sc.end:.2f} · {sc.d["type"]} -->')
        out.append(f'      <div id="{sc.id}" class="scene clip" data-start="{sc.start:.2f}" data-duration="{sc.end - sc.start + 0.05:.2f}" '
                   f'data-track-index="{1 + sc.i % 2}" style="background: {bg}">')
        out += sc.bg
        out.append('      </div>')
    for sc in scenes:
        out += sc.media
    for sc in scenes:
        if sc.over:
            out.append(f'      <div id="{sc.id}-o" class="overlay clip" data-start="{sc.start:.2f}" data-duration="{sc.end - sc.start + 0.05:.2f}" data-track-index="{3 + sc.i % 2}">')
            out += sc.over
            out.append('      </div>')
    out += ['      <div id="wipe"><div id="wipe-b" class="bar-w" data-layout-allow-overflow></div><div id="wipe-a" class="bar-w" data-layout-allow-overflow></div></div>',
            '      <div id="fadeout"></div>',
            f'      <audio id="voice" src="assets/audio/voz.wav" data-start="0" data-duration="{voice_len}" data-track-index="40" data-volume="1"></audio>',
            '    </div>', '    <script>', '      (function () {', JS_HELPERS]
    for sc in scenes:
        out.append(f'        /* {sc.id} · {sc.d["type"]} */')
        for spec in sc.anims:
            fn, sel, t, *rest = spec
            args = ", ".join(json.dumps(x) for x in [sel, round(t, 2), *[round(r, 3) if isinstance(r, float) else r for r in rest]])
            out.append(f'        F.{fn}({args});')
    boundaries = [sc.start for sc in scenes[1:]]
    out.append(f'        {json.dumps(boundaries)}.forEach(wipe);')
    out.append(f'        tl.to("#fadeout", {{ opacity: 1, duration: 0.8, ease: "power1.in" }}, {total - 0.9:.2f});')
    out += ['        window.__timelines = window.__timelines || {};', f'        window.__timelines["{plan["slug"]}"] = tl;',
            '      })();', '    </script>', '  </body>', '</html>', '']
    (project / "index.html").write_text("\n".join(out), encoding="utf-8")

    # the voice: the original's audio over the covered range, faded at both ends
    audio = project / "assets" / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    voice = audio / "voz.wav"
    if not voice.exists():
        amap = ["-map", plan["audio_map"]] if plan.get("audio_map") else []
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(voice_len), "-i", str(ROOT / plan["source"]), *amap, "-vn",
                        "-af", f"afade=t=in:st=0:d=0.12,afade=t=out:st={voice_len - 0.35:.2f}:d=0.35,loudnorm=I=-17:TP=-1.5:LRA=11",
                        "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", "-y", str(voice)], check=True)
    (project / "timing.json").write_text(json.dumps(
        [{"id": sc.id, "type": sc.d["type"], "start": sc.start, "end": sc.end} for sc in scenes], indent=1), encoding="utf-8")
    print(f"{len(scenes)} scenes · {total:.1f}s · {project / 'index.html'}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
