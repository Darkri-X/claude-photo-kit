#!/usr/bin/env python3
"""Make share-ready copies of finished photos: crop, resize, sharpen,
convert to sRGB, strip metadata and compress. Also makes side-by-side
comparison images.

Needs Python 3.9+ and Pillow (pip install pillow). It never changes the
input files; it only writes new files to --out.

Examples
  python tools/photo_out.py export IMG_1075_B-natural.jpg --preset ig-4x5 --out insta
  python tools/photo_out.py export IMG_1075_B-natural.jpg --preset ig-4x5 --focus 0.62,0.5 --out insta
  python tools/photo_out.py export IMG_1075_B-natural.jpg --preset ig-story --fit pad --out insta
  python tools/photo_out.py export folder_of_jpgs --preset web --out web
  python tools/photo_out.py compare before.jpg after.jpg --out compare.jpg
  python tools/photo_out.py presets

Every export prints one JSON line per file with what was written, so Claude
can check it.
"""

import argparse
import io
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageOps
except ImportError:
    sys.exit("Pillow is not installed. Run: python -m pip install pillow")

# width, height (exact output) or long_edge; max_kb is a ceiling, not a target.
PRESETS = {
    "ig-4x5":       {"size": (1080, 1350), "max_kb": 1600, "why": "Instagram feed portrait, the usual default"},
    "ig-3x4":       {"size": (1080, 1440), "max_kb": 1600, "why": "Instagram feed tall, matches the 3:4 profile grid"},
    "ig-1x1":       {"size": (1080, 1080), "max_kb": 1600, "why": "Instagram feed square"},
    "ig-landscape": {"size": (1080, 566),  "max_kb": 1200, "why": "Instagram feed landscape, 1.91:1"},
    "ig-story":     {"size": (1080, 1920), "max_kb": 2000, "why": "Instagram story, reel cover, 9:16 wallpaper"},
    "web":          {"long_edge": 2048,    "max_kb": 1000, "why": "web galleries, forums, marketplace listings"},
    "email":        {"long_edge": 1600,    "max_kb": 500,  "why": "email and messaging"},
    "wallpaper-16x9": {"size": (3840, 2160), "max_kb": 6000, "why": "4K monitor wallpaper"},
}

SRGB = ImageCms.createProfile("sRGB")
SRGB_BYTES = ImageCms.ImageCmsProfile(SRGB).tobytes()
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}


def to_srgb(img):
    """Convert to 8-bit sRGB using the embedded profile, if any."""
    icc = img.info.get("icc_profile")
    if img.mode not in ("RGB", "RGBA", "L"):
        img = img.convert("RGB")
    if img.mode in ("RGBA", "L"):
        img = img.convert("RGB")
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            desc = ImageCms.getProfileDescription(src).strip().lower()
            if "srgb" not in desc:
                img = ImageCms.profileToProfile(img, src, SRGB, renderingIntent=0, outputMode="RGB")
                return img, f"converted from {desc}"
            return img, "already sRGB"
        except Exception as exc:  # broken profile: keep pixels, say so
            return img, f"profile unreadable ({exc}); assumed sRGB"
    return img, "no profile; assumed sRGB"


def crop_box(w, h, ratio, focus, box):
    """Largest box of the given ratio, centred as near to focus as fits."""
    if box:
        x0, y0, x1, y1 = box
        return (round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))
    rw, rh = ratio
    if w / h > rw / rh:      # too wide: cut the sides
        cw, ch = round(h * rw / rh), h
    else:                    # too tall: cut top and bottom
        cw, ch = w, round(w * rh / rw)
    fx, fy = focus
    left = min(max(round(fx * w - cw / 2), 0), w - cw)
    top = min(max(round(fy * h - ch / 2), 0), h - ch)
    return (left, top, left + cw, top + ch)


def pad_to(img, size):
    """Fit the whole photo inside size, on a blurred, darkened copy of itself."""
    tw, th = size
    bg = ImageOps.fit(img, size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = Image.eval(bg, lambda v: int(v * 0.55))
    fg = ImageOps.contain(img, size, Image.LANCZOS)
    bg.paste(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
    return bg


def sharpen_for(img, scale, amount):
    """Output sharpening after downsizing. Stronger the more it shrank."""
    if amount <= 0 or scale >= 0.95:
        return img
    radius = 0.6 if scale > 0.5 else 0.8 if scale > 0.25 else 1.0
    percent = int(amount * (60 if scale > 0.5 else 80 if scale > 0.25 else 100))
    return img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))


def save_jpeg(img, path, quality, max_kb, min_quality, exif):
    """Save at quality, stepping down until under max_kb or min_quality."""
    q = quality
    while True:
        buf = io.BytesIO()
        kwargs = dict(format="JPEG", quality=q, optimize=True, progressive=True,
                      subsampling=0 if q >= 88 else 2, icc_profile=SRGB_BYTES)
        if exif:
            kwargs["exif"] = exif
        img.save(buf, **kwargs)
        kb = buf.tell() / 1024
        if not max_kb or kb <= max_kb or q <= min_quality:
            path.write_bytes(buf.getvalue())
            return q, round(kb)
        q -= 3


def keep_credit_only(src):
    """EXIF with only Artist and Copyright, everything else (GPS, camera) gone."""
    exif = src.getexif()
    keep = Image.Exif()
    for tag in (0x013B, 0x8298):  # Artist, Copyright
        if exif.get(tag):
            keep[tag] = exif[tag]
    return keep.tobytes() if len(keep) else b""


def export_one(path, args, preset):
    src = Image.open(path)
    src = ImageOps.exif_transpose(src)
    credit = keep_credit_only(src) if args.keep_credit else b""
    img, colour = to_srgb(src)
    w, h = img.size

    if "size" in preset:
        tw, th = preset["size"]
        if args.fit == "pad":
            out = pad_to(img, (tw, th))
            used, scale = "whole photo, padded", min(tw / w, th / h)
        else:
            box = crop_box(w, h, (tw, th), args.focus, args.box)
            img = img.crop(box)
            scale = tw / img.width
            out = img.resize((tw, th), Image.LANCZOS) if img.size != (tw, th) else img
            used = f"crop {box} of {w}x{h}"
            if img.width < tw:
                used += " (upscaled: source crop smaller than target)"
    else:
        le = preset["long_edge"]
        scale = min(1.0, le / max(w, h))
        out = img if scale >= 1 else img.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
        used = f"whole photo {w}x{h}"

    out = sharpen_for(out, scale, args.sharpen)
    tag = args.suffix or args.preset
    dest = Path(args.out) / f"{path.stem}_{tag}.jpg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and not args.overwrite:
        return {"file": str(path), "skipped": str(dest), "reason": "exists; use --overwrite"}
    q, kb = save_jpeg(out, dest, args.quality, args.max_kb or preset.get("max_kb"), args.min_quality, credit)

    result = {"file": str(path), "wrote": str(dest), "size": list(out.size), "kb": kb,
              "quality": q, "colour": colour, "source": used, "sharpen_scale": round(scale, 3),
              "metadata": "Artist and Copyright only" if credit else "all removed"}
    if args.grid_preview and "size" in preset:
        gw, gh = out.size
        gbox = crop_box(gw, gh, (3, 4), (0.5, 0.5), None)
        g = out.crop(gbox).resize((360, 480), Image.LANCZOS)
        gdest = Path(args.out) / "_grid-preview" / f"{path.stem}_{tag}_grid.jpg"
        gdest.parent.mkdir(parents=True, exist_ok=True)
        g.save(gdest, quality=85)
        result["grid_preview"] = str(gdest)
    return result


def cmd_export(args):
    preset = dict(PRESETS[args.preset]) if args.preset != "custom" else {}
    if args.preset == "custom":
        if args.ratio:
            rw, rh = (int(v) for v in args.ratio.split(":"))
            preset["size"] = (args.long_edge, round(args.long_edge * rh / rw)) if rw >= rh \
                else (round(args.long_edge * rw / rh), args.long_edge)
        else:
            preset["long_edge"] = args.long_edge
    files = []
    for item in args.inputs:
        p = Path(item)
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in IMAGE_EXT)
        else:
            files.append(p)
    if not files:
        sys.exit("No image files found.")
    for f in files:
        try:
            print(json.dumps(export_one(f, args, preset)))
        except Exception as exc:
            print(json.dumps({"file": str(f), "error": str(exc)}))


def cmd_compare(args):
    """Side by side (or stacked for wide photos), labelled, for quick review."""
    imgs = [to_srgb(ImageOps.exif_transpose(Image.open(p)))[0] for p in args.images]
    labels = args.labels.split(",") if args.labels else [Path(p).stem for p in args.images]
    wide = imgs[0].width > imgs[0].height * 1.2
    target = args.size
    tiles = []
    for im in imgs:
        s = target / (im.width if wide else im.height)
        tiles.append(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS))
    gap, bar = 12, 44
    if wide:
        W = max(t.width for t in tiles)
        H = sum(t.height + bar for t in tiles) + gap * (len(tiles) - 1)
    else:
        W = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
        H = max(t.height for t in tiles) + bar
    sheet = Image.new("RGB", (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    x = y = 0
    for t, label in zip(tiles, labels):
        d.text((x + 10, y + 12), label.strip(), fill=(235, 235, 235))
        sheet.paste(t, (x, y + bar))
        if wide:
            y += t.height + bar + gap
        else:
            x += t.width + gap
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest, quality=88)
    print(json.dumps({"wrote": str(dest), "size": list(sheet.size), "layout": "stacked" if wide else "side by side"}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("export", help="make share-ready copies")
    e.add_argument("inputs", nargs="+", help="image files or folders")
    e.add_argument("--preset", required=True, choices=list(PRESETS) + ["custom"])
    e.add_argument("--out", required=True, help="output folder")
    e.add_argument("--focus", default="0.5,0.5", help="crop centre as x,y fractions (0 to 1)")
    e.add_argument("--box", help="exact crop as x0,y0,x1,y1 fractions; overrides --focus")
    e.add_argument("--fit", choices=["crop", "pad"], default="crop", help="pad keeps the whole photo on a blurred background")
    e.add_argument("--sharpen", type=float, default=1.0, help="output sharpening strength, 0 to turn off, 1 default")
    e.add_argument("--quality", type=int, default=92)
    e.add_argument("--min-quality", type=int, default=80)
    e.add_argument("--max-kb", type=int, help="override the preset's size ceiling")
    e.add_argument("--long-edge", type=int, default=2048, help="for --preset custom")
    e.add_argument("--ratio", help="for --preset custom, like 16:9")
    e.add_argument("--suffix", help="name tag instead of the preset name")
    e.add_argument("--keep-credit", action="store_true", help="keep Artist and Copyright, strip the rest")
    e.add_argument("--grid-preview", action="store_true", help="also save how it looks on the 3:4 profile grid")
    e.add_argument("--overwrite", action="store_true")
    e.set_defaults(func=cmd_export)

    c = sub.add_parser("compare", help="side-by-side review image")
    c.add_argument("images", nargs="+")
    c.add_argument("--out", required=True)
    c.add_argument("--labels", help="comma-separated labels")
    c.add_argument("--size", type=int, default=900, help="height (or width when stacked) of each photo")
    c.set_defaults(func=cmd_compare)

    p = sub.add_parser("presets", help="list presets")
    p.set_defaults(func=lambda a: [print(f"{k:15} {v.get('size', ('long edge', v.get('long_edge')))}  max {v['max_kb']} KB  {v['why']}") for k, v in PRESETS.items()])

    args = ap.parse_args()
    if getattr(args, "focus", None):
        args.focus = tuple(float(v) for v in args.focus.split(","))
    if getattr(args, "box", None):
        args.box = tuple(float(v) for v in args.box.split(","))
    args.func(args)


if __name__ == "__main__":
    main()
