#!/usr/bin/env python3
"""Start a launch video project: HyperFrames scaffold, the starter film, GSAP and sound.

    python3 new_video.py my-product-video --format mobile --seconds 30
    python3 new_video.py my-reel --format mobile --social --seconds 20

Formats: desktop (1920x1080), mobile (1080x1920), square (1080x1080).
Needs Node 22.19 or later and FFmpeg.
"""
import argparse
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HYPERFRAMES = "hyperframes@0.10.62"  # the version this skill was tested with
GSAP = "gsap@3.15.0"
FORMATS = {"desktop": ("landscape", 1920, 1080), "mobile": ("portrait", 1080, 1920), "square": ("square", 1080, 1080)}
SKILL = pathlib.Path(__file__).resolve().parent.parent


def run(*cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=pathlib.Path)
    ap.add_argument("--format", choices=FORMATS, default="desktop")
    ap.add_argument("--seconds", type=float, default=35)
    ap.add_argument("--social", action="store_true", help="mobile only: keep words clear of the TikTok, Reels and Shorts buttons")
    args = ap.parse_args()
    if args.social and args.format != "mobile":
        ap.error("--social goes with --format mobile")
    out = args.folder.resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} already has files in it. Give each cut its own folder.")
    out.parent.mkdir(parents=True, exist_ok=True)
    preset, width, height = FORMATS[args.format]

    run("npx", "--yes", HYPERFRAMES, "init", out.name, "--example", "blank", "--resolution", preset,
        "--non-interactive", "--skip-skills", cwd=out.parent, stdout=subprocess.DEVNULL)

    shutil.copytree(SKILL / "assets" / "template", out, dirs_exist_ok=True)
    page = out / "index.html"
    src = page.read_text(encoding="utf-8")
    safe = "social" if args.social else "full"
    src = src.replace('data-resolution="landscape" data-safe="full"', f'data-resolution="{preset}" data-safe="{safe}"')
    src = src.replace("width=1920, height=1080", f"width={width}, height={height}")
    src = re.sub(r'data-width="\d+" data-height="\d+"', f'data-width="{width}" data-height="{height}"', src)
    page.write_text(src, encoding="utf-8")

    # GSAP is free to use but not open source, so it is fetched per project, not kept in this skill.
    vendor = out / "assets" / "vendor"
    vendor.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        run("npm", "pack", GSAP, "--silent", cwd=tmp, stdout=subprocess.DEVNULL)
        with tarfile.open(next(pathlib.Path(tmp).glob("*.tgz"))) as tar:
            (vendor / "gsap.min.js").write_bytes(tar.extractfile("package/dist/gsap.min.js").read())

    run(sys.executable, SKILL / "scripts" / "retime.py", page, "--seconds", args.seconds)
    run(sys.executable, SKILL / "scripts" / "make_sfx.py", page, out / "assets" / "audio" / "sfx.wav")
    print(f"\n{out} is ready: {args.format}, {width}x{height}, {args.seconds:g}s.")


if __name__ == "__main__":
    main()
