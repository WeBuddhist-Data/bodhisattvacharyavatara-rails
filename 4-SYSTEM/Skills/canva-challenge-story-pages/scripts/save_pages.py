"""Save exported Canva story pages as <page>.jpg for the canva-challenge-story-pages skill.

    python save_pages.py <first> <last> <urls.txt> [--dest FOLDER] [--overwrite]

urls.txt holds the download links returned by the Canva export (any text or JSON
containing them). The page number is read from each link (".../0171-<hash>.jpg").

All pages are downloaded and checked first; nothing is saved unless every page passes.
Existing files are never replaced unless --overwrite is given.
Needs Pillow.
"""
import argparse
import io
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

DEST = Path(
    r"C:\Users\tiger\OneDrive\Documents\Works\ཡུན་རིང་ལས་འཆར།\WeBuddhist"
    r"\Thumbnails and Sharing Pictures"
    r"\02_Tibetan  Bodhisattva Daily Challenge Shareable Photos"
)
SIZE = (1080, 1920)
LINK = re.compile(r"https://export-download\.canva\.com/[^\s\"'<>\\]+?/(\d+)-[0-9a-f]+\.jpg\?[^\s\"'<>\\]+")


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("first", type=int)
    ap.add_argument("last", type=int)
    ap.add_argument("urls", type=Path)
    ap.add_argument("--dest", type=Path, default=DEST)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()

    wanted = list(range(a.first, a.last + 1))
    if not wanted:
        sys.exit("Empty page range.")
    if not a.dest.is_dir():
        sys.exit(f"Folder not found: {a.dest}")

    links = {int(m.group(1)): m.group(0) for m in LINK.finditer(a.urls.read_text(encoding="utf-8"))}
    missing = [n for n in wanted if n not in links]
    if missing:
        sys.exit(f"No download link for pages: {missing}")

    existing = [n for n in wanted if (a.dest / f"{n}.jpg").exists()]
    if existing and not a.overwrite:
        sys.exit(f"Already in the folder, nothing saved: {existing}. Ask before using --overwrite.")

    data = {}
    with ThreadPoolExecutor(4) as pool:
        blobs = list(pool.map(fetch, [links[n] for n in wanted]))
    for n, blob in zip(wanted, blobs):
        img = Image.open(io.BytesIO(blob))
        img.load()
        if img.format != "JPEG" or img.size != SIZE:
            sys.exit(f"Page {n} is {img.format} {img.size}, expected JPEG {SIZE}. Nothing saved.")
        data[n] = blob

    for n, blob in data.items():
        (a.dest / f"{n}.jpg").write_bytes(blob)
        print(f"{n}.jpg  {len(blob) // 1024} KB")
    print(f"Saved {len(data)} pages to {a.dest}")


if __name__ == "__main__":
    main()
