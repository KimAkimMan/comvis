# Ringkasan EDA Dika

Kode dan pembahasan lengkap: [01_eda_dika.ipynb](../../01_eda_dika.ipynb).

Dataset: **709 gambar**, **709 terbaca**, **0 gagal baca**.

| Kelas | Jumlah | Persentase |
| --- | ---: | ---: |
| leopard | 236 | 33.29% |
| jaguar | 238 | 33.57% |
| cheetah | 235 | 33.15% |

Rasio kelas terbesar/terkecil: 1.0128.

## Karakteristik data

Ukuran: 224 × 224 (709 gambar).
Format: {'JPEG': 709}. Mode warna: {'RGB': 709}.
Proses resize dan rasio foto asal sebelum diterima belum diketahui.

## Temuan untuk Hakim

Kelompok identik byte: 0; identik piksel: 0.
Kandidat terkait: **16 pasangan** (13 otomatis dan 3 tambahan visual).
Kandidat lintas kelas pada pencarian ini: 0; pasangan lain tetap dapat terlewat.
**57 baris temuan** pada **49 gambar unik**. Satu gambar dapat memiliki beberapa catatan.

| Jenis temuan | Baris | Gambar unik |
| --- | ---: | ---: |
| kandidat_sumber_terkait | 32 | 31 |
| watermark_teks | 9 | 9 |
| label_meragukan | 7 | 7 |
| latar_cutout | 5 | 5 |
| multi_objek | 2 | 2 |
| anotasi_buatan | 1 | 1 |
| detail_visual_rendah | 1 | 1 |

## Tindak lanjut

1. Hakim memverifikasi kandidat label dan sumber gambar tanpa langsung menganggap dugaan sebagai koreksi pasti.
2. Verifikasi pasangan terkait, termasuk cermin/crop, sebelum menetapkan grup split.
3. Tinjau watermark, anotasi, latar cutout, multiobjek, dan detail rendah; catat keputusan pembersihan.
4. Sepakati kebutuhan input dengan Deco; EDA tidak menetapkan pipeline atau arsitektur final.

## Berkas serah terima

- `image_inventory.csv`: metadata, hash, dan indikator visual semua gambar.
- `temuan_eda.csv`: path, jenis temuan, alasan, dan rekomendasi.
- `duplicate_pairs.csv`: kedua path, metode, orientasi, dan jarak hash kandidat.
- `contact_sheet_index.csv` serta `contact_sheets/`: cakupan tinjauan thumbnail.
- `figures/`: grafik dan contoh visual; `summary.json`: angka dan versi dependensi.

## Batas pemeriksaan

Keterbacaan dan metadata diperiksa untuk seluruh kandidat. Tinjauan visual awal mencakup contact sheet semua gambar terbaca dan pembesaran kandidat pada resolusi file. Ini bukan verifikasi taksonomi ahli. Hash dan skor kualitas hanyalah penyaring; tidak semua crop, olahan, atau masalah label pasti ditemukan.
Sumber dataset belum diketahui. Gambar mentah dipertahankan; tidak dilakukan pembersihan final, koreksi label, split, augmentasi latihan, atau modeling.
