# Serah terima model ke Android

Saat fondasi dibuat, repositori belum memuat model `.tflite` hasil training. Fitur inferensi belum aktif. Rencana model proyek adalah object detection YOLO26n yang dilatih kelompok dari nol, dengan acuan pada [kebutuhan model](../../KEBUTUHAN_YOLO.md).

## Artefak dari Deco

Serahkan hasil final berikut sebelum implementasi parser tensor:

| Artefak | Isi wajib |
| --- | --- |
| `model.tflite` | Model hasil ekspor dari checkpoint kelompok yang dipilih melalui validation |
| `labels.txt` | Tiga baris berurutan: `leopard`, `jaguar`, `cheetah` |
| `metadata.json` | Kontrak input/output/preprocessing/postprocessing di bawah |
| Catatan ekspor | Checkpoint sumber, versi Ultralytics/Python/exporter, perintah/opsi ekspor, dan checksum SHA-256 artefak |
| Contoh pembanding | Beberapa foto tetap dan hasil Python dari artefak TFLite yang sama: kelas, confidence, kotak, koordinat, threshold, serta toleransi perbandingan |
| Catatan evaluasi | Metrik validation/test dan keterbatasan model yang boleh dijelaskan pada demo |

Nama berkas final disepakati sebelum dirujuk oleh kode. Letakkan hanya artefak yang perlu berjalan di perangkat dalam `assets/models/`; checkpoint training, dataset, dan log eksperimen tetap di luar aplikasi. Jangan menambahkan berkas `.tflite` kosong agar seolah model sudah tersedia.

Fondasi sudah menyediakan `assets/models/labels.txt` dan `model_metadata.template.json`. Template berstatus `awaiting_export`; nilai `null` berarti belum diverifikasi. Salin ke metadata final, isi dari artefak ekspor yang benar-benar diuji, dan perbarui deklarasi asset setelah model tersedia. Jangan mengganti nilai kosong dengan asumsi dari model lain.

## Kontrak yang harus diverifikasi

| Bagian metadata | Hal yang dicatat |
| --- | --- |
| Identitas | Versi model, task `detect`, SHA-256, sumber checkpoint, tanggal ekspor, lisensi dan batas distribusi |
| Kelas | `0 = leopard`, `1 = jaguar`, `2 = cheetah`; cocok dengan `outputs/preprocessing/class_mapping.json` |
| Input | Nama/index setiap tensor, shape nyata, batch, urutan dimensi, dtype, ruang/urutan warna |
| Kuantisasi | Scale dan zero-point input/output, termasuk per-axis bila ada; isi eksplisit bila tidak dikuantisasi |
| Geometri | Ukuran input, kebijakan resize, letterbox, warna padding, aturan pembulatan, stride bila relevan, serta transformasi balik ke foto asli |
| Normalisasi | Rentang input, pembagian/offset/mean/std yang tepat, dan urutan langkah |
| Output | Jumlah tensor, nama/index, shape, dtype, arti setiap dimensi/kolom, satuan koordinat dan format kotak |
| Postprocessing | Bentuk skor, apakah sigmoid/objectness sudah diterapkan, NMS ada di graph atau di luar, IoU, batas deteksi, dan filtering kelas |
| Runtime | Operator/delegate yang diperlukan, mode CPU pembanding, ABI Android yang diuji, dan dukungan akselerator yang benar-benar diverifikasi |

Jangan mengasumsikan tensor `[1, 84, 8400]`, empat kelas, format keluaran YOLOv8, atau kebutuhan NMS hanya dari nama YOLO. YOLO26 memiliki jalur keluaran yang bergantung pada head/opsi ekspor; dokumentasikan artefak final sesuai [dokumentasi YOLO26](https://docs.ultralytics.com/models/yolo26/). Jangan menerapkan NMS dua kali pada output yang sudah diproses.

Fondasi hanya memasang `flutter_litert`, tanpa runtime Flex/Select TF Ops. Ekspor awal harus menggunakan operator builtin yang didukung runtime bundel. Lakukan smoke test pemuatan dan inferensi artefak TFLite final; bila ekspor ternyata memerlukan Flex atau operator khusus, hentikan integrasi parser sampai format ekspor/runtime disepakati ulang.

## Batas integrasi Flutter

`flutter_litert` menyediakan runtime, bukan preprocessing dan parser khusus model proyek. Service inferensi ditempatkan di `features/detection/data/services/`; repository membungkus pemuatan/inferensi, dan controller mengubah state UI. API `Interpreter` atau `CompiledModel` dipilih berdasarkan format model serta hasil pembanding, mengikuti [panduan runtime](https://pub.dev/packages/flutter_litert).

Load model sekali sesuai lifecycle service, lepaskan resource saat tidak dipakai, dan pindahkan kerja berat dari UI thread ketika implementasi dibuat. Foto asli tetap menjadi acuan overlay: simpan transformasi orientasi, skala, serta padding agar kotak hasil dapat dipetakan balik. Jangan mengulang normalisasi, aktivasi skor, atau penekanan kotak yang sudah menjadi bagian dari graph.

Threshold UI adalah usulan produk: 50% awal, 10–90% dengan langkah 5%. Threshold tersebut perlu diterapkan pada skor yang sudah dikonfirmasi; nilainya bukan metrik akurasi model. Jika nilai awal berubah setelah evaluasi, perbarui konfigurasi aplikasi dan rancangan bersama.

## Pemeriksaan sebelum status siap

1. Verifikasi checksum, label, shape, dtype, dan kemampuan memuat model di Android.
2. Jalankan contoh pembanding pada CPU terlebih dahulu, lalu cocokkan kelas, skor, dan kotak dengan toleransi yang disepakati.
3. Periksa foto portrait/landscape, EXIF rotation, satu/beberapa objek, serta contoh tanpa objek.
4. Uji threshold, model rusak, asset hilang, alokasi memori, dan pemanggilan inferensi berturut-turut.
5. Bila memakai akselerator, bandingkan lagi dengan CPU; hasil/kecepatan satu perangkat tidak menjadi jaminan perangkat lain.
6. Uji mode pesawat sejak penggunaan pertama dengan model dan native runtime yang dibundel.

Hanya keberhasilan pemuatan dan validasi runtime yang mengizinkan state siap mendeteksi. Foto mockup dan confidence pada folder desain tidak boleh dijadikan fallback hasil inferensi.
