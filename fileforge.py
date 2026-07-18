#!/usr/bin/env python3
"""FileForge — One CLI to process images, PDFs, and files. MIT License."""
import sys, os, argparse, glob, json
from datetime import datetime

VERSION = "0.1.0"


def cmd_compress(args):
    """Compress image (like TinyPNG)."""
    from PIL import Image
    path = args.path
    img = Image.open(path)
    orig = os.path.getsize(path)
    ext = os.path.splitext(path)[1].lower()
    out = args.output or path
    quality = args.quality or 75
    if ext in (".jpg", ".jpeg"):
        img.save(out, "JPEG", optimize=True, quality=quality)
    elif ext == ".png":
        img.save(out, "PNG", optimize=True)
    elif ext == ".webp":
        img.save(out, "WEBP", quality=quality)
    new = os.path.getsize(out) if os.path.exists(out) else orig
    saved = (1 - new / orig) * 100 if orig > 0 else 0
    print(f"  {path}: {_fmt(orig)} -> {_fmt(new)} ({saved:.0f}% saved)")


def cmd_resize(args):
    """Resize image."""
    from PIL import Image
    img = Image.open(args.path)
    w = args.width or img.width
    h = args.height or img.height
    if not args.width and not args.height:
        print("  Specify --width or --height")
        return
    if args.width and not args.height:
        ratio = args.width / img.width
        h = int(img.height * ratio)
    elif args.height and not args.width:
        ratio = args.height / img.height
        w = int(img.width * ratio)
    img = img.resize((w, h), Image.LANCZOS)
    out = args.output or args.path
    img.save(out)
    print(f"  {args.path} -> {out} ({w}x{h})")


def cmd_convert(args):
    """Convert image format."""
    from PIL import Image
    img = Image.open(args.path)
    out = args.output or os.path.splitext(args.path)[0] + "." + args.to
    img.save(out)
    print(f"  {args.path} -> {out}")


def cmd_optimize(args):
    """Optimize for web."""
    from PIL import Image
    path = args.path
    img = Image.open(path)
    out = args.output or path
    if img.mode == "RGBA":
        img.save(out, "PNG", optimize=True)
    else:
        img.convert("RGB").save(out, "JPEG", optimize=True, quality=82)
    print(f"  Optimized: {out}")


def cmd_remove_bg(args):
    """Remove background (basic chroma key)."""
    from PIL import Image
    img = Image.open(args.path).convert("RGBA")
    color = args.color or (255, 255, 255)
    threshold = args.threshold or 100
    datas = img.getdata()
    new_data = []
    for item in datas:
        r, g, b, a = item[:4]
        dist = ((r - color[0]) ** 2 + (g - color[1]) ** 2 + (b - color[2]) ** 2) ** 0.5
        new_data.append((r, g, b, 0) if dist < threshold else (r, g, b, a))
    img.putdata(new_data)
    out = args.output or args.path
    img.save(out, "PNG")
    print(f"  Background removed: {out}")


def cmd_ocr(args):
    """OCR text from image."""
    try:
        import pytesseract
        from PIL import Image
        text = pytesseract.image_to_string(Image.open(args.path), lang=args.lang or "eng")
        print(text.strip())
    except ImportError:
        print("  Install pytesseract: pip install pytesseract")
        print("  Also install Tesseract: https://github.com/tesseract-ocr/tesseract")


def cmd_pdf_merge(args):
    """Merge PDFs."""
    import fitz
    doc = fitz.open()
    for p in args.paths:
        doc.insert_pdf(fitz.open(p))
    out = args.output or "merged.pdf"
    doc.save(out)
    doc.close()
    print(f"  Merged {len(args.paths)} PDFs -> {out}")


def cmd_pdf_split(args):
    """Split PDF."""
    import fitz
    doc = fitz.open(args.path)
    pages = args.pages or "1-"
    out = args.output or "split"
    os.makedirs(out, exist_ok=True)
    for i, page in enumerate(doc):
        new = fitz.open()
        new.insert_pdf(doc, from_page=i, to_page=i)
        path = os.path.join(out, f"page_{i+1}.pdf")
        new.save(path)
        new.close()
        print(f"  {path}")
    doc.close()


def cmd_batch(args):
    """Batch process files."""
    pattern = args.pattern
    files = glob.glob(pattern)
    if not files:
        print(f"  No files matching: {pattern}")
        return
    for path in files:
        print(f"  {path}")
        if args.resize:
            cmd_resize(argparse.Namespace(path=path, output=path,
                                          width=args.resize, height=0))
        if args.compress:
            cmd_compress(argparse.Namespace(path=path, output=path, quality=75))


def cmd_watermark(args):
    """Add text watermark to image."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.open(args.path).convert("RGBA")
    overlay = Image.new("RGBA", img.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)
    text = args.text or "Watermark"
    try:
        font = ImageFont.truetype("arial.ttf", args.size or 36)
    except:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = img.width - tw - 20
    y = img.height - th - 20
    draw.text((x, y), text, font=font, fill=(255, 255, 255, args.opacity or 128))
    result = Image.alpha_composite(img, overlay)
    out = args.output or args.path
    result.convert("RGB").save(out, "JPEG", quality=90)
    print(f"  Watermark added: {out}")


def cmd_info(args):
    """Show file metadata."""
    path = args.path
    if path.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")):
        from PIL import Image
        img = Image.open(path)
        print(f"  Format: {img.format}")
        print(f"  Size:   {img.size[0]}x{img.size[1]}")
        print(f"  Mode:   {img.mode}")
    elif path.lower().endswith(".pdf"):
        import fitz
        doc = fitz.open(path)
        print(f"  Pages:  {doc.page_count}")
        doc.close()
    print(f"  File:   {_fmt(os.path.getsize(path))}")


def _fmt(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def main():
    p = argparse.ArgumentParser(description="FileForge — image/PDF/file processing CLI")
    p.add_argument("--version", action="store_true", help="Show version")
    sub = p.add_subparsers(dest="command")

    # compress
    cp = sub.add_parser("compress", help="Compress image (like TinyPNG)")
    cp.add_argument("path"); cp.add_argument("-o", "--output"); cp.add_argument("-q", "--quality", type=int)

    # resize
    rp = sub.add_parser("resize", help="Resize image")
    rp.add_argument("path"); rp.add_argument("-o", "--output"); rp.add_argument("-w", "--width", type=int)
    rp.add_argument("--height", type=int)

    # convert
    cv = sub.add_parser("convert", help="Convert image format")
    cv.add_argument("path"); cv.add_argument("--to", required=True); cv.add_argument("-o", "--output")

    # optimize
    op = sub.add_parser("optimize", help="Optimize for web")
    op.add_argument("path"); op.add_argument("-o", "--output")

    # remove-bg
    rb = sub.add_parser("remove-bg", help="Remove background")
    rb.add_argument("path"); rb.add_argument("-o", "--output"); rb.add_argument("--color", nargs=3, type=int)
    rb.add_argument("--threshold", type=int, default=100)

    # ocr
    oc = sub.add_parser("ocr", help="Extract text (OCR)")
    oc.add_argument("path"); oc.add_argument("--lang", default="eng")

    # pdf-merge
    pm = sub.add_parser("pdf-merge", help="Merge PDFs")
    pm.add_argument("paths", nargs="+"); pm.add_argument("-o", "--output")

    # pdf-split
    ps = sub.add_parser("pdf-split", help="Split PDF")
    ps.add_argument("path"); ps.add_argument("-o", "--output"); ps.add_argument("--pages")

    # batch
    bp = sub.add_parser("batch", help="Batch process files")
    bp.add_argument("pattern"); bp.add_argument("--resize", type=int); bp.add_argument("--compress", action="store_true")

    # watermark
    wp = sub.add_parser("watermark", help="Add watermark")
    wp.add_argument("path"); wp.add_argument("-o", "--output"); wp.add_argument("--text", default="Watermark")
    wp.add_argument("--size", type=int, default=36); wp.add_argument("--opacity", type=int, default=128)

    # info
    ip = sub.add_parser("info", help="Show file info")
    ip.add_argument("path")

    args = p.parse_args()
    if args.version: print(f"FileForge v{VERSION}"); return
    if not args.command: p.print_help(); return

    cmds = {
        "compress": cmd_compress, "resize": cmd_resize, "convert": cmd_convert,
        "optimize": cmd_optimize, "remove-bg": cmd_remove_bg, "ocr": cmd_ocr,
        "pdf-merge": cmd_pdf_merge, "pdf-split": cmd_pdf_split, "batch": cmd_batch,
        "watermark": cmd_watermark, "info": cmd_info,
    }
    cmds[args.command](args)


if __name__ == "__main__":
    main()
