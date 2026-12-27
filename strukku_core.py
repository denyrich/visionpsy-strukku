"""StrukKu core: parse Indonesian receipt text / VisionPsy2 JSON output,
validate arithmetic, flag uncertain rows, export CSV/JSON.

No network, no dependencies. Used by the CLI runner and the test suite;
the web app (index.html) mirrors the same rules in JavaScript.
"""
import csv
import io
import json
import re

# Indonesian money: 15.000 / 15,000 / Rp15.000 / 15000 / 15rb
MONEY_RE = re.compile(r"(?:rp\.?\s*)?(\d{1,3}(?:[.,]\d{3})+|\d+)(?:\s*(rb|ribu|k))?", re.I)
TOTAL_WORDS = ("total", "jumlah", "grand total", "bayar", "tagihan")
SKIP_WORDS = ("kembali", "kembalian", "tunai", "cash", "debit", "qris",
              "terima kasih", "thank", "no.", "kasir", "telp", "jl.", "jalan")


def parse_money(text):
    """Return int rupiah from an Indonesian-formatted amount, or None."""
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return int(round(text))
    m = MONEY_RE.search(str(text).replace("\xa0", " "))
    if not m:
        return None
    digits = re.sub(r"[.,]", "", m.group(1))
    value = int(digits)
    if m.group(2):
        value *= 1000
    return value


def _clean_name(name):
    return re.sub(r"\s+", " ", name).strip(" .-:*xX")


def parse_receipt_text(text):
    """Parse plain receipt text (model transcription or OCR) into items.

    Returns dict: merchant, items[{name, qty, unit_price, amount, uncertain}],
    total (stated), computed_total, diff, ok, warnings[].
    """
    items, total, merchant, warnings = [], None, None, []
    lines = [ln.strip() for ln in str(text).splitlines() if ln.strip()]
    for i, line in enumerate(lines):
        low = line.lower()
        amounts = [parse_money(m.group(0)) for m in MONEY_RE.finditer(line)]
        amounts = [a for a in amounts if a is not None]
        if merchant is None and i == 0 and not amounts:
            merchant = line
            continue
        if any(w in low for w in SKIP_WORDS) and not any(t in low for t in TOTAL_WORDS):
            continue
        if any(t in low for t in TOTAL_WORDS) and amounts:
            total = amounts[-1]
            continue
        if not amounts:
            continue
        # qty patterns: "2 x 5.000", "2x5000", "x2"
        qty, unit = 1, None
        qm = re.search(r"(\d+)\s*[xX]\s*(?:rp\.?\s*)?([\d.,]+)", line)
        if qm:
            qty = int(qm.group(1))
            unit = parse_money(qm.group(2))
        amount = amounts[-1]
        if unit is not None and qty * unit == amount and len(amounts) >= 2:
            pass  # explicit line total present
        elif unit is not None and len(amounts) == 1:
            amount = qty * unit
        name = MONEY_RE.sub("", line)
        name = re.sub(r"\d+\s*[xX]\b", "", name)
        name = _clean_name(name)
        if not name:
            warnings.append(f"Baris tanpa nama item dilewati: {line!r}")
            continue
        uncertain = bool(re.search(r"[?~]|tidak jelas|blur|buram", low)) or qty <= 0
        if unit is None and qty > 1:
            unit = amount // qty if amount % qty == 0 else None
            uncertain = uncertain or unit is None
        items.append({"name": name, "qty": qty, "unit_price": unit,
                      "amount": amount, "uncertain": uncertain})
    return validate({"merchant": merchant, "items": items, "total": total,
                     "warnings": warnings})


def parse_model_json(raw):
    """Parse VisionPsy2 JSON answer (tolerates code fences / surrounding text)."""
    if isinstance(raw, dict):
        data = raw
    else:
        m = re.search(r"\{.*\}", str(raw), re.S)
        if not m:
            raise ValueError("Tidak ada JSON di jawaban model")
        data = json.loads(m.group(0))
    items = []
    for it in data.get("items", []):
        qty = int(it.get("qty") or 1)
        unit = parse_money(it.get("unit_price", it.get("price")))
        amount = parse_money(it.get("amount", it.get("subtotal")))
        if amount is None and unit is not None:
            amount = qty * unit
        if unit is None and amount is not None and qty:
            unit = amount // qty if amount % qty == 0 else None
        items.append({"name": _clean_name(str(it.get("name", "?"))),
                      "qty": qty, "unit_price": unit, "amount": amount,
                      "uncertain": bool(it.get("uncertain")) or amount is None})
    return validate({"merchant": data.get("merchant"),
                     "date": data.get("date"), "items": items,
                     "total": parse_money(data.get("total")), "warnings": []})


def validate(receipt):
    items = receipt.get("items", [])
    computed = sum(it["amount"] or 0 for it in items)
    total = receipt.get("total")
    diff = (computed - total) if total is not None else None
    warnings = list(receipt.get("warnings", []))
    for it in items:
        if it.get("unit_price") is not None and it["qty"] * it["unit_price"] != it["amount"]:
            it["uncertain"] = True
            warnings.append(
                f"{it['name']}: qty x harga ({it['qty']} x {it['unit_price']}) "
                f"!= jumlah ({it['amount']})")
    if total is None:
        warnings.append("Total tidak terbaca dari struk")
    elif diff != 0:
        warnings.append(f"Selisih aritmetika: jumlah item {computed} vs total struk {total} (diff {diff})")
    receipt.update({"computed_total": computed, "diff": diff,
                    "ok": total is not None and diff == 0 and not any(
                        it["uncertain"] for it in items),
                    "warnings": warnings})
    return receipt


def to_csv(receipt):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["merchant", "item", "qty", "unit_price", "amount", "uncertain"])
    for it in receipt["items"]:
        w.writerow([receipt.get("merchant") or "", it["name"], it["qty"],
                    it["unit_price"] if it["unit_price"] is not None else "",
                    it["amount"] if it["amount"] is not None else "",
                    "yes" if it["uncertain"] else ""])
    w.writerow(["", "TOTAL (struk)", "", "", receipt.get("total") or "", ""])
    w.writerow(["", "TOTAL (hitung)", "", "", receipt["computed_total"], ""])
    return buf.getvalue()


PROMPT = (
    "Read this Indonesian shop receipt photo. Reply with JSON only, no explanation, "
    "in this exact shape: {\"merchant\": string or null, \"date\": string or null, "
    "\"items\": [{\"name\": string, \"qty\": number, \"unit_price\": number or null, "
    "\"amount\": number, \"uncertain\": boolean}], \"total\": number or null}. "
    "Amounts are plain rupiah numbers without thousand separators (15000 not 15.000). "
    "Set uncertain=true for any row you cannot read clearly. Do not invent items."
)
