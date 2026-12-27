# RESULTS — StrukKu (Track 01 Everyday apps)

Status: **prototype stage (before 11 Jan)**. Parser/validator verified by
tests; real VisionPsy2 runs happen in the hackathon week and raw model
answers will be pasted here verbatim. Nothing below is a fabricated model
result.

## Test cases (ground truth: `samples/ground-truth.json`)

| # | Case | Image | Expected total | Model answer | Final result | Corrections |
|---|------|-------|----------------|--------------|--------------|-------------|
| 1 | Clean minimarket receipt | `samples/struk-1-bersih.png` | Rp145.000 (3 items) | _pending real run_ | parser: ✓ exact | — |
| 2 | **Tricky: faded + blurred thermal receipt** | `samples/struk-2-pudar.png` | Rp43.000 (3 items) | _pending real run_ | parser flags `?` rows uncertain | — |
| 3 | Building-materials note (units: sak/rit/kg) | `samples/struk-3-nota.png` | Rp460.000 (3 items) | _pending real run_ | parser: ✓ exact | — |

## Parser/validator verification (done, reproducible)

```
$ python3 tests/test_core.py
PASS test_clean_receipt
PASS test_mismatch_flagged
PASS test_model_json_with_fence
PASS test_money
PASS test_uncertain_and_csv
ALL TESTS PASS
```

Covered: Indonesian money formats (`Rp15.000`, `15,000`, `15rb`),
qty × unit-price rows, cash/change lines ignored, arithmetic mismatch
flagged with the exact diff, uncertain rows surfaced, CSV export.

## Tricky case write-up (to complete after real run)

- Expected: Nasi campur 2×15.000, Es teh 2×5.000, Kerupuk 1×3.000, total 43.000.
- VisionPsy2 returned: _pending_
- What we'd like Research to improve: _pending — likely digit confusion on
  faded thermal print (5↔6, 3↔8) and unit words (sak/rit) in notes._

## What might still go wrong

- Handwritten amounts, receipts photographed at an angle, stamps over totals.
- Model inventing a plausible row — mitigated by the arithmetic check:
  invented rows break the sum and get flagged, not booked.
