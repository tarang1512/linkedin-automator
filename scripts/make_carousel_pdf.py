#!/usr/bin/env python3
"""Bundle rendered carousel slides into a LinkedIn document-post PDF.

LinkedIn document posts (carousels) need a PDF, not images. Slides must already be
1080x1350 JPEGs (the instagram-carousel-skill renders exactly that).

Usage:
  python3 make_carousel_pdf.py <slides-dir> <out.pdf>
  python3 make_carousel_pdf.py /tmp/caro/out ~/Downloads/linkedin-carousel.pdf
"""
import glob
import sys
from pathlib import Path

from PIL import Image

MAX_BYTES = 100 * 1024 * 1024  # LinkedIn limit
MAX_PAGES = 300


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1]).expanduser()
    out = Path(sys.argv[2]).expanduser()

    files = sorted(glob.glob(str(src / "slide-*.jpg")) + glob.glob(str(src / "slide-*.png")))
    if not files:
        print(f"no slide-*.jpg found in {src}")
        return 1
    if len(files) > MAX_PAGES:
        print(f"too many slides: {len(files)} > {MAX_PAGES}")
        return 1

    imgs = [Image.open(f).convert("RGB") for f in files]
    sizes = {i.size for i in imgs}
    if len(sizes) > 1:
        print(f"warning: mixed slide sizes {sizes}; LinkedIn expects uniform pages")

    out.parent.mkdir(parents=True, exist_ok=True)
    imgs[0].save(out, save_all=True, append_images=imgs[1:], resolution=150.0, quality=88)

    size = out.stat().st_size
    if size > MAX_BYTES:
        print(f"FAIL: {size} bytes exceeds LinkedIn's 100MB limit")
        return 1

    print(f"{out}  pages={len(imgs)}  size={size}  size_px={imgs[0].size[0]}x{imgs[0].size[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
