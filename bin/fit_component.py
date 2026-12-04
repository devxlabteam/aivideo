#!/usr/bin/env python3
"""Give a local copy of a catalog block or component a long enough duration.

Mounted components keep their own timing and do not inherit the host clip's
duration. It hides in several places, and missing one makes the graphic vanish
after its demo length (4 or 5 s):
  - data-duration on the #root and on inner clip divs
  - data-composition-duration on <html>
  - a hard-coded `var duration = N;` in the script
  - the script's fallback, used because the runtime drops #root's data-duration
    when it mounts the template

    python3 fit_component.py <component.html> [seconds]
"""
import re
import sys
from pathlib import Path

PATTERNS = [
    (r'(data-duration=")[\d.]+(")', r"\g<1>{s}\2"),
    (r'(data-composition-duration=")[\d.]+(")', r"\g<1>{s}\2"),
    (r'(dataset\.duration\s*\|\|\s*")[\d.]+(")', r"\g<1>{s}\2"),
    (r'(durationValue\s*>\s*0\s*\?\s*durationValue\s*:\s*)[\d.]+', r"\g<1>{s}"),
    (r'(getAttribute\("data-duration"\)\)\s*\|\|\s*)[\d.]+', r"\g<1>{s}"),
    (r'(var duration = )[\d.]+(;)', r"\g<1>{s}\2"),
]


def main(path, seconds):
    f = Path(path)
    text = f.read_text(encoding="utf-8")
    total = 0
    for pattern, repl in PATTERNS:
        text, n = re.subn(pattern, repl.format(s=seconds), text)
        total += n
    f.write_text(text, encoding="utf-8")
    print(f"{f.name}: {total} duration references set to {seconds}s")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else "60")
