#!/usr/bin/env python3
"""Run QVAC VisionPsy2 locally on a receipt photo, then validate with StrukKu core.

Setup (official example): Python >=3.10, transformers>=5.9, torch>=2.4, torchvision.
  pip install -r requirements.txt
Usage:
  python run_visionpsy.py samples/struk-1.png
  python run_visionpsy.py foto.jpg --model qvac/VisionPsy2-490M --out hasil.json
The image goes before the question and enable_thinking=False, per the official
Hugging Face example. Everything runs on-device; no cloud call is made.
"""
import argparse
import json
import sys
import time

from strukku_core import PROMPT, parse_model_json, to_csv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--model", default="qvac/VisionPsy2-850M")
    ap.add_argument("--out", help="write validated JSON here")
    ap.add_argument("--csv", help="write CSV here")
    args = ap.parse_args()

    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor

    t0 = time.time()
    processor = AutoProcessor.from_pretrained(args.model)
    model = AutoModelForImageTextToText.from_pretrained(
        args.model, dtype=torch.bfloat16, device_map="auto")
    image = Image.open(args.image).convert("RGB")
    messages = [{"role": "user", "content": [
        {"type": "image", "image": image},
        {"type": "text", "text": PROMPT},
    ]}]
    inputs = processor.apply_chat_template(
        messages, add_generation_prompt=True, tokenize=True, return_dict=True,
        return_tensors="pt", enable_thinking=False).to(model.device)
    out = model.generate(**inputs, max_new_tokens=512, do_sample=False)
    answer = processor.batch_decode(
        out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
    elapsed = time.time() - t0
    print(f"--- raw model answer ({args.model}, {elapsed:.1f}s incl. load) ---")
    print(answer)
    try:
        receipt = parse_model_json(answer)
    except Exception as e:  # keep the raw answer visible for RESULTS.md
        print(f"PARSE FAILED: {e}", file=sys.stderr)
        return 1
    print("--- validated ---")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    if args.out:
        with open(args.out, "w") as f:
            json.dump(receipt, f, indent=2, ensure_ascii=False)
    if args.csv:
        with open(args.csv, "w") as f:
            f.write(to_csv(receipt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
