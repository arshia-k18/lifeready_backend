"""
extract_images.py
Run: python extract_images.py
Extracts all embedded images from data/3.docx into media/lesson_images/lesson3/
using python-docx. Renames them 001.ext, 002.ext, ... in document order.
"""
from pathlib import Path
from docx import Document
import os

DOCX_PATH = Path("data/4.docx")
OUT_DIR = Path("media/lesson_images/lesson4")
OUT_DIR.mkdir(parents=True, exist_ok=True)

doc = Document(DOCX_PATH)

# Map rId -> image part
image_parts = []
for rel in doc.part.rels.values():
    if "image" in rel.reltype:
        image_parts.append(rel.target_part)

print(f"Found {len(image_parts)} image parts in {DOCX_PATH}")

for idx, part in enumerate(image_parts, start=1):
    ext = part.partname.ext or ".png"
    fname = f"{idx:03d}{ext}"
    out_path = OUT_DIR / fname
    out_path.write_bytes(part.blob)
    print(f"  saved {out_path}")

print("Done.")