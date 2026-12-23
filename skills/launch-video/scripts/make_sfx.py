#!/usr/bin/env python3
"""Synthesize the film's sound effects from the cue list in index.html. No samples, no licences.

    python3 make_sfx.py path/to/index.html path/to/assets/audio/sfx.wav

Each cue is {"id", "shot", "at", "sound", "gain"?}, with "at" in the shot's own time.
Sounds: key, tap, pop, thud, boom, whoosh, chime.
"""
import array
import json
import math
import os
import random
import re
import sys
import wave

RATE = 48000
rng = random.Random(7)  # fixed, so the same film always gets the same sound


def tone(seconds, fn):
    return [fn(i / RATE) for i in range(int(seconds * RATE))]


def sine(freq, t):
    return math.sin(2 * math.pi * freq * t)


def noise():
    return rng.uniform(-1, 1)


def whoosh(seconds=0.5):
    out, low = [], 0.0
    for i in range(int(seconds * RATE)):
        low += 0.08 * (noise() - low)
        out.append(low * 3 * math.sin(math.pi * i / (seconds * RATE)) ** 2)
    return out


SOUNDS = {
    "key": lambda: tone(0.045, lambda t: 0.5 * noise() * math.exp(-140 * t) + 0.4 * sine(2300, t) * math.exp(-220 * t) + 0.6 * sine(180, t) * math.exp(-60 * t)),
    "tap": lambda: tone(0.09, lambda t: 0.8 * sine(520, t) * math.exp(-55 * t) + 0.2 * noise() * math.exp(-200 * t)),
    "pop": lambda: tone(0.12, lambda t: 0.7 * sine(300 + 900 * t, t) * math.exp(-35 * t)),
    "thud": lambda: tone(0.25, lambda t: 0.7 * sine(110, t) * math.exp(-16 * t) + 0.15 * noise() * math.exp(-80 * t)),
    "boom": lambda: tone(0.5, lambda t: sine(58, t) * math.exp(-8 * t) + 0.35 * noise() * math.exp(-80 * t)),
    "whoosh": whoosh,
    "chime": lambda: tone(0.7, lambda t: 0.35 * (sine(880, t) + sine(1318.5, t) * (t > 0.09)) * math.exp(-6 * t)),
}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    html_path, out_path = sys.argv[1:]
    with open(html_path, encoding="utf-8") as f:
        src = f.read()
    starts = {}
    for tag in re.findall(r"<section\b[^>]*>", src):
        starts[re.search(r'\bid="([^"]+)"', tag).group(1)] = float(re.search(r'data-start="([^"]+)"', tag).group(1))
    total = float(re.search(r'<div id="root"[^>]*\bdata-duration="([^"]+)"', src).group(1))
    cues = json.loads(re.search(r'<script[^>]*id="cues"[^>]*>(.*?)</script>', src, re.S).group(1))

    mix = array.array("d", bytes(8 * int(total * RATE)))
    for c in cues:
        if c["sound"] not in SOUNDS:
            sys.exit(f"Unknown sound {c['sound']!r} in cue {c['id']}. Choose from: {', '.join(SOUNDS)}")
        first = int((starts[c["shot"]] + c["at"]) * RATE)
        for i, v in enumerate(SOUNDS[c["sound"]]()):
            if first + i < len(mix):
                mix[first + i] += v * c.get("gain", 1.0)

    peak = max((abs(v) for v in mix), default=0) or 1
    pcm = array.array("h", (int(v / peak * 0.8 * 32767) for v in mix))
    if sys.byteorder == "big":
        pcm.byteswap()
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    print(f"{out_path}: {len(cues)} cues, {total:g}s")


if __name__ == "__main__":
    main()
