# StrukKu 🧾

**Track 01 · Everyday apps — VisionPsy Hackathon (Tether/QVAC)**

Indonesian micro-shops (warung/UMKM) still keep books from paper receipts:
thermal prints that fade, handwritten notes, amounts like `2 x 17.500`.
StrukKu turns a receipt photo into structured JSON/CSV **entirely on-device**
with QVAC VisionPsy2, then checks the arithmetic and flags rows a human
should re-check. The photo never leaves the device — no cloud OCR bill,
no customer data uploaded.

## How it works

```
receipt photo ──▶ VisionPsy2-850M (local, Transformers) ──▶ JSON answer
                                                              │
        CSV / JSON export ◀── arithmetic validation ◀── parser (strukku_core.py)
                              (item sum vs stated total,
                               qty × price per row, uncertain flags)
```

The model reads; the code verifies. If the items don't add up to the printed
total, StrukKu says so instead of silently booking wrong numbers.

## Run it

Web UI (no build, works offline after first load):

```bash
python3 -m http.server 8000   # then open http://localhost:8000
```

Local model inference (official VisionPsy2 setup: Python ≥3.10,
`transformers>=5.9`, PyTorch ≥2.4, torchvision):

```bash
pip install -r requirements.txt
python run_visionpsy.py samples/struk-1-bersih.png --out hasil.json --csv hasil.csv
python run_visionpsy.py foto-struk.jpg --model qvac/VisionPsy2-490M   # smaller/faster
```

Image goes before the question, `enable_thinking=False`, greedy decoding —
exactly as the official Hugging Face example. Prompt is in
`strukku_core.py` (`PROMPT`): JSON-only answer, plain rupiah numbers,
`uncertain=true` for rows the model cannot read clearly.

## Tests & samples

```bash
python3 make_samples.py     # regenerate the 3 synthetic receipts
python3 tests/test_core.py  # parser/validator tests (no model needed)
```

`samples/` holds three synthetic receipts (no personal data) with
`ground-truth.json`: a clean minimarket receipt, a **faded/blurry thermal
receipt** (the required tricky case), and a building-materials note.
See `RESULTS.md` for expected vs actual per case.

## What was built when (honesty box)

- **Before 11 Jan (prototype, allowed):** parser/validator core, web UI,
  synthetic samples, inference runner script, tests.
- **During 11–17 Jan (hackathon week):** real VisionPsy2 runs on the three
  cases + real warung receipts, prompt tuning from failures, RESULTS.md
  filled with raw model answers, demo video.

## Device / model

- Model: `qvac/VisionPsy2-850M` (fallback `qvac/VisionPsy2-490M`), Apache-2.0
- Runner: stock Transformers, no custom modeling code
- TODO at submission: record exact device + latency from the real runs
