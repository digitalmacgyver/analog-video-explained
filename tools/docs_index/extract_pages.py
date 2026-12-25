#!/usr/bin/env python3
"""Extract per-page text and page images from the reference documents.

This is step one of building the reference index: it turns each PDF in the
docs directory into a folder of small, greppable, viewable files so nobody
(human or agent) has to re-parse a 150-page PDF to find one timing chart.

For every document it writes, under <index>/docs/<slug>/ :

    pages/p###.txt        text of page ### (pdftotext -layout; tesseract OCR
                          when the page has no usable text layer)
    page_images/p###.jpg  the page rendered at 110 dpi, for viewing figures
    manifest.json         source file, checksum, page count, per-page
                          character counts, which pages were OCR'd, and the
                          figure/table captions found on each page

and a top-level <index>/manifest.json listing every document.

Originals are never modified. Re-running is safe: finished documents are
skipped unless --force is given.

USAGE
    python3 tools/docs_index/extract_pages.py [--docs DIR] [--index DIR]
                                              [--only SLUG ...] [--force]

Needs the system tools pdfinfo, pdftotext, pdftoppm (poppler) and tesseract.
Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEFAULT_DOCS = Path("/wintmp/analog_video/docs")

# slug -> source filename. Slugs are stable identifiers used across the index.
DOCUMENTS = {
    "smpte_170m": "SMPTE Standard 170m.pdf",
    "itu_r_bt601_7": "ITU-R BT601-7.pdf",
    "tek_tv_measurement_ntsc_systems": "Television Measurement - NTSC Systems.pdf",
    "tek_ntsc_video_measurements": "NTSC Video Measurements.pdf",
    "gvg_ntsc_studio_timing": "NTSC Studio Timing Principles and Applications Grass Valley Group.pdf",
    "us_color_tv_fundamentals": "US color television fundamentals - a review.pdf",
    "engineer_guide_encoding_decoding": "engineer_guide_encoding_decoding.pdf",
    "composite_decoder_wp": "compositedecoder_wp_tp2_sections_explained.pdf",
    "ampex_videotape_recording_1986": "Ampex-Videotape-Recording-1986.pdf",
    "ampex_tbc6_manual_pal": "ampex_tbc-6_digital_time_base_corrector_pal.pdf",
    "avr2tbc": "AVR2TBC.pdf",
    "smpte_eg27_2004": "eg0027-2004_stable2010.pdf",
    "adi_an850_adllt": "Analog Devices ADLLT Application Note.pdf",
    "video_signal_dropouts": "Video Signal Dropouts in Analog VCRs.pdf",
    "sw_tpg20_manual": "SW TPG20 User Manual.pdf",
    "att_tv_signal_analysis_1963": "Television-Signal-Analysis-2nd-Edition-ATandT-1963.pdf",
    "ennes_tv_broadcasting_systems_maintenance": "Television-Broadcasting-Systems-Maintenance-Ennes.pdf",
    "itu_r_rep_bt2575": "R-REP-BT.2575-2026-PDF-E.pdf",
    "sw_test_chart_2": "The_Snell_and_Wilcox_Test_Chart_2_What_is_it.pdf",
    # The maker's manuals for three DPS units, added by the author on 2026-12-24.
    "dps_470_manual": "DPS-470.pdf",
    "dps_295_manual": "DPS-295.pdf",
    "dps_575_manual": "DPS-575_manual.pdf",
}

# Other files that belong to a document's entry (indexed once): a
# byte-identical copy under another name, or a second source read with it.
ALIASES = {
    "sw_tpg20_manual": ["tpg20_21_page_58.pdf"],
    "sw_test_chart_2": ["tp2_description_updated_ntsc.txt"],   # the same web page saved as text
}

# Loose images that belong in the index: slug -> {page number: filename}.
IMAGE_SETS = {
    "tbc_description_pngs": {52: "tbc_description_p52.png", 53: "tbc_description_p53.png"},
}

MIN_TEXT_CHARS = 100  # fewer non-space characters than this => try OCR
PAGE_IMAGE_DPI = 110
OCR_DPI = 300
OCR_TIMEOUT_S = 90
CAPTION_RE = re.compile(r"^\s*((?:Figure|Fig\.|FIGURE|Table|TABLE)\s*[A-Z]?\.?\d+[\w.\-]*.{0,90})", re.M)


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_info(pdf: Path) -> dict:
    out = run(["pdfinfo", str(pdf)]).stdout.decode("utf-8", "replace")
    info = {}
    for line in out.splitlines():
        key, _, value = line.partition(":")
        info[key.strip()] = value.strip()
    return info


def page_texts(pdf: Path, n_pages: int) -> list[str]:
    """Text of every page. One pdftotext pass, split on form feeds."""
    out = run(["pdftotext", "-layout", str(pdf), "-"]).stdout.decode("utf-8", "replace")
    chunks = out.split("\f")
    if chunks and not chunks[-1].strip():
        chunks = chunks[:-1]
    if len(chunks) == n_pages:
        return chunks
    # Page count mismatch (rare): fall back to one call per page.
    texts = []
    for n in range(1, n_pages + 1):
        t = run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(pdf), "-"]).stdout
        texts.append(t.decode("utf-8", "replace").replace("\f", ""))
    return texts


def ocr_image(image: Path) -> str:
    """OCR one image. Returns "" if tesseract gives up on it.

    OMP_THREAD_LIMIT=1 matters: several tesseract processes each spawning a
    thread per core is dramatically slower than one thread each. The timeout
    covers dense line-art pages, where tesseract can grind for minutes.
    """
    env = dict(os.environ, OMP_THREAD_LIMIT="1")
    try:
        out = run(["tesseract", str(image), "stdout", "--psm", "3", "-l", "eng"],
                  env=env, timeout=OCR_TIMEOUT_S)
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
        return ""
    return out.stdout.decode("utf-8", "replace")


def ocr_pdf_page(pdf: Path, page: int) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "pg"
        run(["pdftoppm", "-r", str(OCR_DPI), "-gray", "-png", "-singlefile",
             "-f", str(page), "-l", str(page), str(pdf), str(prefix)])
        return ocr_image(prefix.with_suffix(".png"))


def render_page_images(pdf: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "pg"
        run(["pdftoppm", "-r", str(PAGE_IMAGE_DPI), "-jpeg", "-jpegopt", "quality=82",
             str(pdf), str(prefix)])
        for img in sorted(Path(tmp).glob("pg-*.jpg")):
            page = int(img.stem.split("-")[-1])
            shutil.copyfile(img, out_dir / f"p{page:03d}.jpg")


def captions(text: str) -> list[str]:
    found = [" ".join(m.group(1).split()) for m in CAPTION_RE.finditer(text)]
    return found[:12]


def nonspace(text: str) -> int:
    return len("".join(text.split()))


def extract_pdf(slug: str, pdf: Path, index: Path, force: bool) -> dict:
    out = index / "docs" / slug
    manifest_path = out / "manifest.json"
    if manifest_path.exists() and not force:
        return json.loads(manifest_path.read_text())

    info = pdf_info(pdf)
    n_pages = int(info["Pages"])
    texts = page_texts(pdf, n_pages)

    needs_ocr = [i + 1 for i, t in enumerate(texts) if nonspace(t) < MIN_TEXT_CHARS]
    ocr_used = []
    if needs_ocr:
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda p: ocr_pdf_page(pdf, p), needs_ocr))
        for page, ocr_text in zip(needs_ocr, results):
            if nonspace(ocr_text) > nonspace(texts[page - 1]):
                texts[page - 1] = ocr_text
                ocr_used.append(page)

    pages_dir = out / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    for i, text in enumerate(texts, start=1):
        (pages_dir / f"p{i:03d}.txt").write_text(text, encoding="utf-8")

    render_page_images(pdf, out / "page_images")

    manifest = {
        "slug": slug,
        "kind": "pdf",
        "source": pdf.name,
        "aliases": ALIASES.get(slug, []),
        "sha256": sha256(pdf),
        "pdf_title": info.get("Title", ""),
        "pages": n_pages,
        "page_image_dpi": PAGE_IMAGE_DPI,
        "page_chars": [nonspace(t) for t in texts],
        "ocr_pages": ocr_used,
        "captions": {str(i): c for i, t in enumerate(texts, start=1) if (c := captions(t))},
    }
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def extract_image_set(slug: str, files: dict[int, str], docs: Path, index: Path, force: bool) -> dict:
    out = index / "docs" / slug
    manifest_path = out / "manifest.json"
    if manifest_path.exists() and not force:
        return json.loads(manifest_path.read_text())
    pages_dir = out / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)
    chars = {}
    for page, name in files.items():
        text = ocr_image(docs / name)
        (pages_dir / f"p{page:03d}.txt").write_text(text, encoding="utf-8")
        chars[str(page)] = nonspace(text)
    manifest = {
        "slug": slug,
        "kind": "images",
        "source": {str(p): n for p, n in files.items()},
        "pages": len(files),
        "page_chars": chars,
        "ocr_pages": sorted(files),
        "note": "Loose page scans; view the original PNGs directly.",
    }
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--docs", type=Path, default=DEFAULT_DOCS, help="directory holding the reference PDFs")
    ap.add_argument("--index", type=Path, default=None, help="index directory (default: <docs>/_index)")
    ap.add_argument("--only", nargs="*", default=None, help="limit to these slugs")
    ap.add_argument("--force", action="store_true", help="re-extract documents that already have a manifest")
    args = ap.parse_args(argv)

    index = args.index or (args.docs / "_index")
    index.mkdir(parents=True, exist_ok=True)

    for tool in ("pdfinfo", "pdftotext", "pdftoppm", "tesseract"):
        if shutil.which(tool) is None:
            print(f"error: required tool not found: {tool}", file=sys.stderr)
            return 2

    summary = []
    for slug, name in DOCUMENTS.items():
        if args.only and slug not in args.only:
            continue
        pdf = args.docs / name
        if not pdf.exists():
            print(f"MISSING  {slug}: {name}", file=sys.stderr)
            continue
        m = extract_pdf(slug, pdf, index, args.force)
        print(f"ok  {slug:36s} {m['pages']:4d} pages, {len(m['ocr_pages']):3d} OCR'd, "
              f"{sum(m['page_chars']):7d} chars", flush=True)
        summary.append({k: m[k] for k in ("slug", "kind", "source", "aliases", "pages", "sha256")})

    for slug, files in IMAGE_SETS.items():
        if args.only and slug not in args.only:
            continue
        m = extract_image_set(slug, files, args.docs, index, args.force)
        print(f"ok  {slug:36s} {m['pages']:4d} images OCR'd", flush=True)
        summary.append({"slug": slug, "kind": "images", "source": m["source"], "pages": m["pages"]})

    if not args.only:
        (index / "manifest.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
