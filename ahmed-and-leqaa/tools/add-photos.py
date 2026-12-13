#!/usr/bin/env python3
"""
Add photos to the gallery in one step.

    pip install pillow            # one time only
    python3 tools/add-photos.py ~/Pictures/us/*.jpg

For every photo it will:
  1. fix the rotation (phones store it in hidden metadata),
  2. save a full-size version  ->  photos/<name>.webp          (lightbox)
  3. save a small version      ->  photos/thumbs/<name>.webp   (gallery grid)
  4. print a ready-made line to paste into js/data.js  ->  PHOTOS = [ ... ]

Run it from the ahmed-and-leqaa folder. Originals are never touched.
"""
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Install it with:  pip install pillow")

ROOT = Path(__file__).resolve().parent.parent
FULL_DIR = ROOT / "photos"
THUMB_DIR = ROOT / "photos" / "thumbs"
FULL_MAX = 1800   # longest side of the lightbox image (px)
THUMB_MAX = 800   # longest side of the grid image (px)


def slug(text: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "photo"


def save(img: Image.Image, path: Path, longest: int, quality: int) -> None:
    img = img.copy()
    img.thumbnail((longest, longest), Image.LANCZOS)  # never upscales
    img.save(path, "WEBP", quality=quality, method=6)


def main(paths: list[str]) -> None:
    if not paths:
        sys.exit(__doc__)
    FULL_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)

    print("\n// ---- paste these inside PHOTOS = [ ... ] in js/data.js ----")
    for p in paths:
        src = Path(p)
        if not src.is_file():
            print(f"// skipped (not a file): {p}")
            continue
        img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        name = slug(src.stem)
        save(img, FULL_DIR / f"{name}.webp", FULL_MAX, 82)
        save(img, THUMB_DIR / f"{name}.webp", THUMB_MAX, 78)
        w, h = img.size
        w, h = (w, h) if max(w, h) <= FULL_MAX else (
            (FULL_MAX, round(h * FULL_MAX / w)) if w >= h else (round(w * FULL_MAX / h), FULL_MAX)
        )
        print(
            f'  {{ id: "{name}", src: "photos/{name}.webp", thumb: "photos/thumbs/{name}.webp", '
            f'w: {w}, h: {h}, caption: "Write a caption here", focus: "50% 40%", shape: "round" }},'
        )
    print("// ------------------------------------------------------------\n")


if __name__ == "__main__":
    main(sys.argv[1:])
