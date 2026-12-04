#!/usr/bin/env python3
"""Write a connect-map sub-composition from precomputed map paths.

Adapted from the catalog's world-map block, but with the geometry baked in
(bin/map_paths.mjs) so rendering needs no fetch and no async timeline. Places
light up in order and an arc draws from each to a shared hub.

    python3 connect_map.py <paths.json> <markers.json> <out.html>

markers.json: {"hub_label": "...", "markers": [{"point": "pr", "country": "630", "label": "Puerto Rico"}, ...]}
Cue times arrive at mount time as the variable "cues": "1.2,3.4,..." seconds from mount start.
"""
import json
import sys
from pathlib import Path


def arc(x0, y0, x1, y1, bend=0.22):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    return f"M{x0:.1f} {y0:.1f} Q{mx - dy * bend:.1f} {my + dx * bend:.1f} {x1:.1f} {y1:.1f}"


def main(paths_file, markers_file, out_file):
    geo = json.loads(Path(paths_file).read_text())
    spec = json.loads(Path(markers_file).read_text())
    pts = geo["points"]
    hx, hy = pts["hub"]
    hub_pos = spec.get("hub_label_pos", {})
    lit = {m["country"] for m in spec["markers"]}
    land = "\n".join(
        f'<path class="land{" lit-" + c["id"] if c["id"] in lit else ""}" d="{c["d"]}"/>' for c in geo["countries"])
    marks = []
    for i, m in enumerate(spec["markers"]):
        x, y = pts[m["point"]]
        # labels default to the outer side of the hub; close neighbours override dx, dy, anchor
        dx = m.get("dx", 18 if x < hx else -18)
        anchor = m.get("anchor", "start" if x < hx else "end")
        dy = m.get("dy", 7)
        marks.append(
            f'<path class="arc" id="arc{i}" pathLength="1" d="{arc(x, y, hx, hy)}"/>'
            f'<circle class="dot" id="dot{i}" cx="{x}" cy="{y}" r="9"/>'
            f'<text class="label" id="lab{i}" x="{x + dx}" y="{y + dy}" text-anchor="{anchor}">{m["label"]}</text>')
    countries = json.dumps([m["country"] for m in spec["markers"]])
    html = f'''<!doctype html>
<!--
  connect-map: places light up one by one and join a shared hub.
  Adapted from the hyperframes catalog world-map block; geometry is baked at
  build time by bin/map_paths.mjs, so there is no network fetch and the paused
  timeline is registered synchronously.
  Variables: cues (string) comma-separated seconds from mount start, one per marker.
  Tokens: --brand, --surface, --fg, --font-body.
-->
<html lang="es" data-composition-variables='[{{"id": "cues", "type": "string", "role": "content", "label": "Cues", "description": "Seconds from mount start at which each marker lights up.", "default": "1,2,3,4"}}]'>
  <head><meta charset="UTF-8" /><title>Connect map</title></head>
  <body>
    <template>
      <div id="root" data-composition-id="connect-map" data-duration="12" data-width="{geo["width"]}" data-height="{geo["height"]}">
        <style>
          #root {{ position: absolute; inset: 0; overflow: hidden; }}
          #root svg {{ width: 100%; height: 100%; display: block; }}
          #root .land {{ fill: var(--surface, #1c1f25); stroke: rgba(232,228,220,0.14); stroke-width: 0.8; opacity: 0; }}
          #root .arc {{ fill: none; stroke: var(--brand, #c9a227); stroke-width: 3; stroke-linecap: round;
                        stroke-dasharray: 1; stroke-dashoffset: 1; opacity: 0.9; }}
          #root .dot {{ fill: var(--brand, #c9a227); }}
          #root .hub {{ fill: var(--fg, #e8e4dc); }}
          #root .hub-ring {{ fill: none; stroke: var(--brand, #c9a227); stroke-width: 3; opacity: 0; }}
          #root .label {{ font-family: var(--font-body, "Source Code Pro", monospace); font-size: 24px;
                          font-weight: 600; letter-spacing: 0.06em; fill: var(--fg, #e8e4dc); }}
          #root .hub-label {{ font-family: var(--font-body, "Source Code Pro", monospace); font-size: 22px;
                              letter-spacing: 0.2em; text-transform: uppercase; fill: var(--brand, #c9a227); }}
        </style>
        <svg viewBox="0 0 {geo["width"]} {geo["height"]}" preserveAspectRatio="xMidYMid meet">
          <g class="lands">{land}</g>
          {"".join(marks)}
          <circle class="hub-ring" id="hubring" cx="{hx}" cy="{hy}" r="16"/>
          <circle class="hub" id="hub" cx="{hx}" cy="{hy}" r="12"/>
          <text class="hub-label" id="hublab" x="{hx + hub_pos.get("dx", 0)}" y="{hy + hub_pos.get("dy", -34)}" text-anchor="{hub_pos.get("anchor", "middle")}">{spec["hub_label"]}</text>
        </svg>
        <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
        <script>
          (function () {{
            var root = document.getElementById("root");
            var vars = window.__hyperframes && window.__hyperframes.getVariables ? window.__hyperframes.getVariables() : {{}};
            var countries = {countries};
            var cues = String(vars.cues || "").split(",").map(Number).filter(function (v) {{ return isFinite(v); }});
            var tl = gsap.timeline({{ paused: true }});
            tl.to(root.querySelectorAll(".land"), {{ opacity: 1, duration: 0.5, stagger: 0.012, ease: "power1.out" }}, 0);
            tl.from("#hub", {{ scale: 0, transformOrigin: "50% 50%", duration: 0.5, ease: "back.out(2)" }}, 0.5);
            tl.from("#hublab", {{ opacity: 0, y: 10, duration: 0.5, ease: "power2.out" }}, 0.7);
            for (var i = 0; i < countries.length; i++) {{
              var t = cues[i] != null ? cues[i] : 1 + i;
              tl.to(root.querySelectorAll(".lit-" + countries[i]), {{ fill: "#6b5a1f", duration: 0.5, ease: "power2.out" }}, t);
              tl.from("#dot" + i, {{ scale: 0, transformOrigin: "50% 50%", duration: 0.45, ease: "back.out(2.2)" }}, t);
              tl.from("#lab" + i, {{ opacity: 0, x: -12, duration: 0.45, ease: "power2.out" }}, t + 0.1);
              tl.to("#arc" + i, {{ strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }}, t + 0.2);
            }}
            var last = (cues.length ? cues[cues.length - 1] : countries.length) + 1.0;
            // the hub answers once everyone is connected: one ring pulse, no loop
            tl.fromTo("#hubring", {{ scale: 1, opacity: 0.9, transformOrigin: "50% 50%" }},
                      {{ scale: 3.2, opacity: 0, duration: 1.2, ease: "power2.out", immediateRender: false }}, last);
            tl.seek(0);
            window.__timelines = window.__timelines || {{}};
            window.__timelines["connect-map"] = tl;
          }})();
        </script>
      </div>
    </template>
  </body>
</html>
'''
    Path(out_file).write_text(html, encoding="utf-8")
    print(f"{out_file} · {len(html) // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
