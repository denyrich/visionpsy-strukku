# SUBMIT — VisionPsy Hackathon (DoraHacks) — StrukKu

## Koreksi fakta penting (cek halaman resmi 27 Des 2026)
- Prize pool builder **2.750 USDT** (1.250/750/500 + Community Reach 250) — BUKAN $50.000.
- Submit dibuka **11 Jan 2027 12:00 UTC**, tutup **17 Jan 2027 16:00 UTC = 23:00 WIB**.
  (Tanggal "12 Jan 01:00" di catatan lama salah; yang benar 17 Jan.)
- Prototype sebelum 11 Jan BOLEH; selama 11–17 Jan harus ada build baru /
  improvement berarti + deklarasi apa yang reused. Submit proyek lama tanpa
  perubahan tidak boleh.
- Deny sudah registered di DoraHacks (26 Des). Form submit baru bisa diisi 11 Jan.

## Deliverable wajib
1. Deskripsi proyek: siapa yang dibantu, apa yang sudah ada/reused, apa yang
   dibangun selama hackathon week.
2. Demo video ≤2 menit, publik (YouTube disarankan), termasuk 1 tricky case.
   Di form: tombol **+ Video** di samping **+ GitHub Repo**.
3. Code: link GitHub/GitLab/Bitbucket publik + setup/run commands, device,
   versi model, prompt, peran tiap tool.
4. Results: link RESULTS.md di repo; 3 contoh (1 blurry/incomplete/confusing),
   tiap contoh: gambar, expected, jawaban asli model, hasil final, koreksi ditandai.
5. Form: 3 pertanyaan (model setup, lokasi results, 1 difficult case untuk Research).

Judging /100: task completion 40, kontribusi VisionPsy2 25, reproducibility 20,
difficult cases 10, demo clarity 5.

## Teks form siap copy

**Project name:** StrukKu — Local Receipt Reader for Indonesian Micro-Shops

**Track:** 01 · Everyday apps

**Description:**
Indonesian micro-shops (warung/UMKM) still do their books from paper receipts:
faded thermal prints, handwritten notes, amounts like "2 x 17.500". StrukKu
turns a receipt photo into structured JSON/CSV entirely on-device with QVAC
VisionPsy2-850M, then verifies the arithmetic — item sum vs printed total,
qty × price per row — and flags rows a human should re-check instead of
silently booking wrong numbers. The photo never leaves the device: no cloud
OCR bill, no customer data uploaded.

What existed before 11 January (prototype): parser/validator core, static web
UI, three synthetic test receipts with ground truth, inference runner script,
unit tests. What I built/improved during the hackathon week: [ISI SETELAH
11 JAN — real VisionPsy2 runs on clean/faded/note receipts, prompt tuning from
failures, RESULTS.md with raw model answers, demo video].

**Model setup (form Q1):** qvac/VisionPsy2-850M via stock Transformers
(transformers>=5.9, PyTorch>=2.4), image before question,
enable_thinking=False, greedy decoding, JSON-only prompt (in repo,
strukku_core.py PROMPT). Device: [ISI device + latency run asli].

**Results location (form Q2):** RESULTS.md in the repo root; ground truth in
samples/ground-truth.json.

**Difficult case (form Q3):** Faded, blurred thermal receipt
(samples/struk-2-pudar.png). Expected total Rp43.000. [ISI jawaban asli model
+ apa yang ingin di-improve Research setelah run asli.]

**GitHub repo:** [ISI setelah push — usulan github.com/denyrich/strukku]
**Demo video:** [ISI link YouTube publik ≤2 menit, termasuk tricky case]

## Sisa langkah (urut)
1. **11–17 Jan (Muse):** jalankan VisionPsy2 asli di 3 sample + struk warung
   nyata (tanpa data pribadi), isi RESULTS.md dengan jawaban mentah model,
   tuning prompt bila gagal, catat device/latency.
2. **Repo publik (Muse, perlu OK Deny untuk push ke GitHub denyrich):**
   push folder ini apa adanya.
3. **Video ≤2 menit (Muse buat, Deny approve sebelum upload):** demo start→finish
   + tricky case pudar; upload YouTube publik, cek link jalan tanpa login.
4. **Submit DoraHacks 11–17 Jan (browser login Deny):** Submit Build, paste teks
   di atas, + GitHub Repo, + Video, jawab 3 pertanyaan form. Deadline keras
   17 Jan 23:00 WIB — target submit 16 Jan.
