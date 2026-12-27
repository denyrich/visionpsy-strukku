#!/usr/bin/env python3
"""Generate synthetic Indonesian receipt images for testing (no personal data).
Three cases required by the Everyday-apps track: clean, faded/blurry (tricky),
and handwritten-style warung note. Ground truth in samples/ground-truth.json.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "samples")
os.makedirs(OUT, exist_ok=True)

CASES = [
    {"file": "struk-1-bersih.png", "merchant": "TOKO MAKMUR JAYA",
     "lines": ["TOKO MAKMUR JAYA", "Jl. Merdeka No. 12", "27/12/2026 10:15",
               "Beras 5kg        1 x 68.000   68.000",
               "Minyak goreng 2L 1 x 42.000   42.000",
               "Gula pasir 1kg   2 x 17.500   35.000",
               "TOTAL                        145.000",
               "Tunai                        150.000",
               "Kembali                        5.000"],
     "items": [{"name": "Beras 5kg", "qty": 1, "unit_price": 68000, "amount": 68000},
               {"name": "Minyak goreng 2L", "qty": 1, "unit_price": 42000, "amount": 42000},
               {"name": "Gula pasir 1kg", "qty": 2, "unit_price": 17500, "amount": 35000}],
     "total": 145000, "tricky": False},
    {"file": "struk-2-pudar.png", "merchant": "WARUNG BU SARI",
     "lines": ["WARUNG BU SARI", "Nasi campur      2 x 15.000   30.000",
               "Es teh           2 x  5.000   10.000",
               "Kerupuk          1 x  3.000    3.000",
               "TOTAL                         43.000"],
     "items": [{"name": "Nasi campur", "qty": 2, "unit_price": 15000, "amount": 30000},
               {"name": "Es teh", "qty": 2, "unit_price": 5000, "amount": 10000},
               {"name": "Kerupuk", "qty": 1, "unit_price": 3000, "amount": 3000}],
     "total": 43000, "tricky": True},
    {"file": "struk-3-nota.png", "merchant": "NOTA - UD BERKAH",
     "lines": ["NOTA - UD BERKAH", "Semen 40kg   3 sak x 58.000  174.000",
               "Pasir 1 rit  1 x 250.000      250.000",
               "Paku 5cm     2 kg x 18.000     36.000",
               "JUMLAH                        460.000"],
     "items": [{"name": "Semen 40kg", "qty": 3, "unit_price": 58000, "amount": 174000},
               {"name": "Pasir 1 rit", "qty": 1, "unit_price": 250000, "amount": 250000},
               {"name": "Paku 5cm", "qty": 2, "unit_price": 18000, "amount": 36000}],
     "total": 460000, "tricky": False},
]


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


for case in CASES:
    img = Image.new("RGB", (760, 90 + 44 * len(case["lines"])), "white")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(case["lines"]):
        d.text((30, 30 + 44 * i), line, fill="black", font=font(26))
    if case["tricky"]:  # faded thermal print + blur, the required tricky case
        img = img.filter(ImageFilter.GaussianBlur(1.6))
        faded = Image.new("RGB", img.size, (235, 235, 230))
        img = Image.blend(img, faded, 0.45)
    img.save(os.path.join(OUT, case["file"]))

with open(os.path.join(OUT, "ground-truth.json"), "w") as f:
    json.dump(CASES, f, indent=2, ensure_ascii=False)
print("wrote", len(CASES), "samples to", OUT)
