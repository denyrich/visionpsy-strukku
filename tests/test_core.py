import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from strukku_core import parse_money, parse_model_json, parse_receipt_text, to_csv


def test_money():
    assert parse_money("Rp15.000") == 15000
    assert parse_money("15,000") == 15000
    assert parse_money("15rb") == 15000
    assert parse_money(17500) == 17500
    assert parse_money("tidak ada") is None


def test_clean_receipt():
    r = parse_receipt_text(
        "TOKO MAKMUR JAYA\nBeras 5kg 1 x 68.000 68.000\n"
        "Gula pasir 1kg 2 x 17.500 35.000\nTOTAL 103.000\n"
        "Tunai 110.000\nKembali 7.000")
    assert r["merchant"] == "TOKO MAKMUR JAYA"
    assert len(r["items"]) == 2
    assert r["computed_total"] == 103000 and r["ok"] is True


def test_mismatch_flagged():
    r = parse_receipt_text("WARUNG\nNasi 2 x 15.000 30.000\nTOTAL 43.000")
    assert r["ok"] is False and r["diff"] == -13000
    assert any("Selisih" in w for w in r["warnings"])


def test_model_json_with_fence():
    r = parse_model_json(
        '```json\n{"merchant":"WARUNG BU SARI","items":['
        '{"name":"Es teh","qty":2,"unit_price":5000,"amount":10000,'
        '"uncertain":false}],"total":10000}\n```')
    assert r["ok"] is True and r["items"][0]["amount"] == 10000


def test_uncertain_and_csv():
    r = parse_model_json({"items": [{"name": "Kerupuk?", "qty": 1,
                                     "amount": 3000, "uncertain": True}],
                          "total": 3000})
    assert r["ok"] is False
    assert "Kerupuk?" in to_csv(r)


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn()
            print("PASS", name)
    print("ALL TESTS PASS")
