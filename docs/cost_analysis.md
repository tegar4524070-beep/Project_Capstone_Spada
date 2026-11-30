# Cost Analysis Template

Gunakan harga resmi model/API yang benar-benar dipakai pada saat pengumpulan. Jangan mengunci angka harga di source code karena harga dapat berubah.

## Rumus
`Biaya bulanan = (interaksi × input_token/1M × harga_input) + (interaksi × output_token/1M × harga_output) + biaya hosting + biaya database/vector store`

## Skenario contoh
- 3.000 interaksi/bulan
- 1.000 input token/interaksi
- 300 output token/interaksi

Total token:
- Input: 3.000.000 token/bulan
- Output: 900.000 token/bulan

Masukkan harga model yang dipilih dari halaman pricing resmi pada saat laporan final.
