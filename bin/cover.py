#!/usr/bin/env python3
"""Write compositions/cover.html for a short from its cover spec.

Same look as the first approved cover: photo full frame with a slow push-in, dark
scrim at the top, series label, brass rule and a League Gothic title. The title
size is picked from the longest line so it never runs past the 900 px column.

    python3 cover.py <portada.json> <project-dir> [series label]

With "orientation": "landscape" it writes a 1920x1080 thumbnail: the scrim comes
from the left and the title sits in the left column, over the empty side.
"""
import json
import sys
from pathlib import Path

MAX_SIZE, COLUMN, GLYPH = 240, 930, 0.33   # League Gothic caps average ~0.33 em wide


def markup(text):
    parts = text.replace("&", "&amp;").replace("<", "&lt;").split("*")
    html = "".join(p if i % 2 == 0 else f'<span class="accent">{p}</span>' for i, p in enumerate(parts))
    return html.replace("|", "<br>")


def main(spec_path, project, series):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    longest = max(len(line.replace("*", "")) for line in spec["title"].split("|"))
    landscape = spec.get("orientation") == "landscape"
    # Landscape "stack": top — the portrait recipe (veil and title from the top, subject
    # in the lower half) applied to a 1920x1080 frame instead of the left-column default.
    top_stack = landscape and spec.get("stack") == "top"
    width, height = (1920, 1080) if landscape else (1080, 1920)
    column = (1780 if top_stack else 960) if landscape else COLUMN
    lines = len(spec["title"].split("|"))
    size = min(MAX_SIZE, int(column / (GLYPH * longest)))
    if top_stack:
        size = min(size, int(372 / (0.88 * lines)))    # keep the title inside the top band
    elif landscape:
        size = min(size, int(820 / (0.88 * lines)))    # keep the block inside the frame height
    # When the generated subject rises into the title zone, the photo slides down
    # and fades into the ink at its top edge instead of fighting the title.
    offset = spec.get("photo_offset", 0)
    photo_style = (f' style="top: {offset}px; -webkit-mask-image: linear-gradient(transparent, #000 {min(offset, 320)}px); '
                   f'mask-image: linear-gradient(transparent, #000 {min(offset, 320)}px)"') if offset else ""
    if top_stack:
        scrim = ("left: 0; right: 0; top: 0; height: 640px; background: linear-gradient(rgba(20,22,26,0.94) 0%, "
                 "rgba(20,22,26,0.74) 48%, rgba(20,22,26,0) 100%);")
    elif landscape:
        scrim = ("left: 0; top: 0; bottom: 0; width: 1200px; background: linear-gradient(90deg, rgba(20,22,26,0.95) 0%, "
                 "rgba(20,22,26,0.80) 55%, rgba(20,22,26,0) 100%);")
    else:
        scrim = ("left: 0; right: 0; top: 0; height: 820px; background: linear-gradient(rgba(20,22,26,0.92) 0%, "
                 "rgba(20,22,26,0.72) 45%, rgba(20,22,26,0) 100%);")
    title_top = 186 if (not landscape or top_stack) else max(186, (height - int(size * 0.88 * lines)) // 2 + 40)
    # Optional tagline under the title (only when the spec sets "cover_sub", so other
    # covers are never changed). A smaller sans line that wraps inside the title column.
    cover_sub = spec.get("cover_sub", "")
    sub_top = title_top + int(size * 0.88 * lines) + 30
    sub_size = 40 if landscape else 36
    sub_html = (f'<div id="subtitle" class="subtitle" style="top: {sub_top}px">{markup(cover_sub)}</div>'
                if cover_sub else "")
    html = f'''<!doctype html>
<html lang="es" data-resolution="{'landscape' if landscape else 'portrait'}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={width}, height={height}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      :root {{ --ink: #14161a; --bone: #e8e4dc; --brass: #c9a227; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: var(--ink); color: var(--bone); }}
      .frame {{ position: absolute; inset: 0; overflow: hidden; background: var(--ink); }}
      .photo-wrap {{ position: absolute; inset: 0; }}
      .photo-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .scrim {{ position: absolute; {scrim} }}
      .series {{ position: absolute; left: 72px; top: 96px; font-family: "Source Code Pro", monospace;
        font-size: 28px; font-weight: 600; letter-spacing: 0.24em; text-transform: uppercase; color: var(--brass); }}
      .rule {{ position: absolute; left: 72px; top: 150px; width: 420px; height: 3px;
        background: var(--brass); transform-origin: left center; }}
      .title {{ position: absolute; left: 66px; top: {title_top}px; width: {column + 20}px; font-family: "League Gothic", sans-serif;
        font-weight: 400; font-size: {size}px; line-height: 0.88; color: var(--bone);
        text-shadow: 0 6px 40px rgba(0,0,0,0.55); }}
      .title .accent {{ color: var(--brass); }}
      .subtitle {{ position: absolute; left: 70px; width: {column - 60}px; font-family: "Inter", sans-serif;
        font-weight: 600; font-size: {sub_size}px; line-height: 1.28; color: var(--bone);
        text-shadow: 0 4px 24px rgba(0,0,0,0.6); }}
      .subtitle .accent {{ color: var(--brass); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="cover" data-start="0" data-duration="3" data-width="{width}" data-height="{height}">
      <div class="frame">
        <div id="photo" class="photo-wrap"{photo_style} data-layout-allow-overflow><img src="assets/img/cover.png" alt="" /></div>
        <div class="scrim"></div>
        <div id="series" class="series">{series}</div>
        <div id="rule" class="rule"></div>
        <div id="title" class="title">{markup(spec["title"])}</div>
        {sub_html}
      </div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      var tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#photo", {{ scale: 1.0 }}, {{ scale: 1.05, duration: 3, ease: "none" }}, 0);
      tl.from("#series", {{ opacity: 0, y: 18, duration: 0.5, ease: "power2.out" }}, 0.1);
      tl.from("#rule", {{ scaleX: 0, duration: 0.6, ease: "power3.out" }}, 0.18);
      tl.from("#title", {{ opacity: 0, y: 60, duration: 0.8, ease: "expo.out" }}, 0.25);
      window.__timelines["cover"] = tl;
    </script>
  </body>
</html>
'''
    out = Path(project) / "compositions" / "cover.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out} · title {size}px")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else "Una Mejor Vida")
