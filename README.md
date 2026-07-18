# FileForge

> **One CLI tool to process images, PDFs, and files — replacing 10+ paid tools.**
> Open-source, MIT, works offline.

## Why

| Paid tool | Price | What it does | FileForge alternative |
|-----------|-------|-------------|----------------------|
| TinyPNG | $39/license | Image compression | `forge compress` |
| Remove.bg | $39/mo | Background removal | `forge remove-bg` |
| PDF Candy | $12/mo | PDF merge/split | `forge pdf-merge`, `forge pdf-split` |
| CleanShot X | $29/one | Screenshot OCR | `forge ocr` |
| Squoosh | free/web | Image optimize | `forge optimize` |
| BatchPhoto | $29/one | Batch watermark | `forge batch --watermark` |
| iLovePDF | $12/mo | PDF tools | `forge pdf-*` |
| JPEGmini | $19/one | JPEG compression | `forge compress --max` |
| uMark | $25/one | Watermark | `forge batch --text` |
| **Total** | **$200+** | **10 tools** | **One `pip install`** |

## Quick Start

```bash
pip install fileforge-cli
forge compress image.png        # Compress image (like TinyPNG)
forge resize photo.jpg -w 800   # Resize
forge pdf-merge a.pdf b.pdf     # Merge PDFs
forge batch *.png --resize 600  # Batch process
forge ocr screenshot.png        # OCR text
```

## All Commands

| Command | What it does | Paid tool replaced |
|---------|-------------|-------------------|
| `forge compress` | Image compression | TinyPNG, JPEGmini |
| `forge resize` | Resize images | ImageMagick |
| `forge convert` | Format conversion | XnConvert |
| `forge optimize` | Web optimization | Squoosh |
| `forge remove-bg` | Background removal | Remove.bg |
| `forge ocr` | OCR text extraction | Adobe Acrobat |
| `forge batch` | Batch processing | BatchPhoto |
| `forge pdf-merge` | Merge PDFs | PDF Candy |
| `forge pdf-split` | Split PDFs | PDF Candy |
| `forge watermark` | Add watermark | uMark |
| `forge info` | File metadata | - |

## Install

```bash
pip install fileforge-cli
```

Requirements: Python 3.9+

## License MIT
