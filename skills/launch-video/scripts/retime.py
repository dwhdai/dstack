#!/usr/bin/env python3
"""Lay the shots end to end from their data-duration, and set every data-start and the total.

    python3 retime.py path/to/index.html            # after changing, adding or reordering shots
    python3 retime.py path/to/index.html --seconds 30   # also fit the shots to a new length

A shot with data-stretch="no" keeps its length when the film gets longer.
A shot may carry data-overlap="0.3" to start that much before the previous one ends.
"""
import argparse
import json
import re
import sys

SHOT = re.compile(r"<section\b[^>]*>")


def get(tag, name, default=None):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return m.group(1) if m else default


def put(tag, name, value):
    text = f"{round(value, 3):g}"
    return re.sub(rf'\b{name}="[^"]*"', f'{name}="{text}"', tag, count=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--seconds", type=float, help="scale all shots so the film lasts this long")
    args = ap.parse_args()
    with open(args.html, encoding="utf-8") as f:
        src = f.read()

    tags = SHOT.findall(src)
    for t in tags:
        if not (get(t, "id") and get(t, "data-start") and get(t, "data-duration")):
            sys.exit(f"Every shot needs id, data-start and data-duration: {t}")
    overlaps = [float(get(t, "data-overlap", 0)) for t in tags]
    lengths = [float(get(t, "data-duration")) for t in tags]
    if args.seconds:
        # A longer film spends the extra time on the shots worth lingering on. A shorter one trims them all.
        target = args.seconds + sum(overlaps)
        keep = [get(t, "data-stretch") == "no" and target > sum(lengths) for t in tags]
        if all(keep):
            keep = [False] * len(tags)
        fixed = sum(n for n, k in zip(lengths, keep) if k)
        scale = (target - fixed) / (sum(lengths) - fixed)
        lengths = [n if k else round(n * scale, 1) for n, k in zip(lengths, keep)]
        last = max(i for i, k in enumerate(keep) if not k)
        lengths[last] = round(lengths[last] + target - sum(lengths), 3)

    now, rows, rebuilt = 0.0, [], iter(range(len(tags)))

    def place(match):
        nonlocal now
        i = next(rebuilt)
        start = max(0.0, now - overlaps[i])
        now = start + lengths[i]
        rows.append((get(tags[i], "id"), start, lengths[i]))
        return put(put(match.group(0), "data-start", start), "data-duration", lengths[i])

    src = SHOT.sub(place, src)
    for pattern in (r'<div id="root"[^>]*>', r'<audio id="(?:sfx|music)"[^>]*>'):
        src = re.sub(pattern, lambda m: put(m.group(0), "data-duration", now), src)
    with open(args.html, "w", encoding="utf-8") as f:
        f.write(src)

    for name, start, length in rows:
        print(f"{start:6.2f}  {length:5.2f}s  {name}")
    print(f"{now:6.2f}  total")

    # Worth a warning, not a failure: a shorter film often needs its actions moved earlier as well.
    ends = {name: length for name, _, length in rows}
    m = re.search(r'<script[^>]*id="cues"[^>]*>(.*?)</script>', src, re.S)
    late = [c for c in json.loads(m.group(1)) if c["at"] >= ends.get(c["shot"], 0)] if m else []
    for c in late:
        print(f"Warning: cue {c['id']} at {c['at']}s is after shot {c['shot']} ends. Move it earlier or lengthen the shot.")


if __name__ == "__main__":
    main()
