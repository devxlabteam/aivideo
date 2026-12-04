#!/usr/bin/env python3
"""Ask the local ComfyUI for a cover background and fit it to 1080x1920.

Reads a cover spec (JSON) and queues the same SDXL graph that produced the first
approved cover: Juggernaut-XL v9, 768x1344 (1344x768 for landscape), dpmpp_2m karras, 30 steps, cfg 4.5.
Fixed seed, so running it again tomorrow gives the same pictures.

    python3 cover_image.py <cover.json> <out-dir>

cover.json: {"slug", "title", "subject", "light", "negative"/"negative_extra", "seed", "batch"}
Writes <out-dir>/candidate-<n>.png at 1080x1920, or 1920x1080 with "orientation": "landscape".
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

SERVER = "http://127.0.0.1:8188"
OUTPUT = Path.home() / "REPO/ComfyUI/output"
# "style" in a spec picks one of these; the default is the moody scene plate.
STYLES = {
    "scene": ("cinematic still photograph, {subject}, {light}, deep shadows, dark moody background, "
              "{space}, palette of near black, warm bone and brass gold highlights, shallow depth of "
              "field, subtle film grain, 50mm lens, highly detailed"),
    # A subject meant to be cut out has to be born on white. The scene style forces
    # "deep shadows, dark moody background", and remove-background then returns a
    # near-empty alpha with no error at all. Generate high-key and key by luminance.
    "cutout": ("cinematic still product photograph, {subject}, {light}, isolated on a plain seamless "
               "pure white background, bright high-key lighting, soft even contact shadow directly "
               "under the subject only, whole object inside the frame with clear margins on every "
               "side, shallow depth of field, subtle film grain, 50mm lens, highly detailed"),
}
STYLE = STYLES["scene"]
# the default simile puts a literal desk lamp in the picture often enough that a spec
# can replace it with "light": a plain description of where the light comes from
LIGHT = "warm single light from upper left like a brass desk lamp"
# portrait: title sits at the top; landscape: title sits in the left column
LAYOUT = {
    "portrait": {"latent": (768, 1344), "out": (1080, 1920),
                 "space": "large empty dark negative space at the top of the frame, subject in the lower half of the frame"},
    # portrait scene for shorts: the text sits low, so the subject goes up
    "portrait_top": {"latent": (768, 1344), "out": (1080, 1920),
                     "space": "subject in the upper half of the frame, large empty dark negative space in the lower half"},
    "landscape": {"latent": (1344, 768), "out": (1920, 1080),
                  "space": "large empty dark negative space on the left half of the frame, subject on the right third of the frame"},
}
NEGATIVE = ("text, letters, words, readable writing, typography, watermark, logo, signature, people, "
            "person, face, hands, fingers, cross, crucifix, religious figure, saint, halo, blue, green, "
            "red, purple, saturated colors, cartoon, anime, illustration, 3d render, blurry, lowres, "
            "deformed, duplicate")


def graph(spec, prefix):
    layout = LAYOUT[spec.get("orientation", "portrait")]
    # "negative" replaces the default list (e.g. to allow colour); "negative_extra" adds to it
    negative = spec.get("negative", NEGATIVE) + (", " + spec["negative_extra"] if spec.get("negative_extra") else "")
    return {
        "1": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": "Juggernaut-XL_v9_RunDiffusionPhoto_v2.safetensors"}},
        "2": {"class_type": "CLIPTextEncode",
              "inputs": {"text": STYLES[spec.get("style", "scene")].format(
                  subject=spec["subject"], space=layout["space"], light=spec.get("light", LIGHT)), "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage",
              "inputs": {"width": layout["latent"][0], "height": layout["latent"][1], "batch_size": spec.get("batch", 2)}},
        "5": {"class_type": "KSampler",
              "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                         "latent_image": ["4", 0], "seed": spec.get("seed", 123456790),
                         "steps": 30, "cfg": 4.5, "sampler_name": "dpmpp_2m",
                         "scheduler": "karras", "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }


def post(path, payload):
    req = urllib.request.Request(SERVER + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


def wait(prompt_id):
    while True:
        history = json.loads(urllib.request.urlopen(f"{SERVER}/history/{prompt_id}").read())
        if prompt_id in history and history[prompt_id].get("outputs"):
            return [img["filename"] for img in history[prompt_id]["outputs"]["7"]["images"]]
        time.sleep(3)


def fit(src, dest, width=1080, height=1920):
    im = Image.open(src).convert("RGB")
    scale = max(width / im.width, height / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - width) // 2, (im.height - height) // 2
    im.crop((left, top, left + width, top + height)).save(dest)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    prefix = f"cover_{spec['slug']}"
    prompt_id = post("/prompt", {"prompt": graph(spec, prefix)})["prompt_id"]
    for n, name in enumerate(wait(prompt_id), 1):
        fit(OUTPUT / name, out / f"candidate-{n}.png", *LAYOUT[spec.get("orientation", "portrait")]["out"])
        print(out / f"candidate-{n}.png")
