// Project a region of the world atlas to static SVG paths, once, at build time.
// Rendering then needs no network and no async work, so every frame is identical.
//
//   node bin/map_paths.mjs <spec.json> <out.json>
//
// spec: {"width", "height", "bounds": [[lonW, latS], [lonE, latN]],
//        "atlas": "countries-50m", "points": {"id": [lon, lat], ...}}
// out:  {"width", "height", "countries": [{"id", "d"}], "points": {"id": [x, y]}}
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { geoMercator, geoPath } from "d3-geo";
import { feature } from "topojson-client";

const require = createRequire(import.meta.url);
const [specPath, outPath] = process.argv.slice(2);
const spec = JSON.parse(readFileSync(specPath, "utf8"));
const atlas = require(`world-atlas/${spec.atlas || "countries-50m"}.json`);
const countries = feature(atlas, atlas.objects.countries).features;

const [[w, s], [e, n]] = spec.bounds;
// two opposite corners: a polygon would depend on winding order on the sphere
const frame = { type: "MultiPoint", coordinates: [[w, s], [e, n]] };
const projection = geoMercator().fitSize([spec.width, spec.height], frame);
const path = geoPath(projection);

const out = { width: spec.width, height: spec.height, countries: [], points: {} };
for (const c of countries) {
  const [[x0, y0], [x1, y1]] = path.bounds(c);
  if (x1 < 0 || y1 < 0 || x0 > spec.width || y0 > spec.height) continue;   // outside the frame
  const d = path(c);
  if (d) out.countries.push({ id: String(c.id).padStart(3, "0"), d: d.replace(/(\.\d)\d+/g, "$1") });
}
for (const [id, lonlat] of Object.entries(spec.points || {})) {
  out.points[id] = projection(lonlat).map((v) => Math.round(v * 10) / 10);
}
writeFileSync(outPath, JSON.stringify(out));
console.log(`${out.countries.length} countries · ${Math.round(JSON.stringify(out).length / 1024)} KB -> ${outPath}`);
