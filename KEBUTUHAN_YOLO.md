# Kebutuhan Deteksi Leopard, Jaguar, dan Cheetah

## Pilihan model

Rekomendasi proyek: **Ultralytics YOLO26n untuk object detection**. Varian nano menjadi pilihan awal yang ringan; hasil prediksi berupa kotak pembatas, nama kelas, dan confidence. [Acuan model](https://docs.ultralytics.com/models/yolo26/).

Latihan tetap **dari nol**, mengikuti pilihan kelompok sebelumnya: mulai dari `yolo26n.yaml` dengan `pretrained=False`. Berkas `yolo26n.pt` pretrained dan varian `-cls` tidak menjadi titik awal eksperimen ini. [Acuan training](https://docs.ultralytics.com/modes/train/).

Dokumen ini adalah rencana. Anotasi, preprocessing deteksi, dan training belum dikerjakan; cell Python Hakim dan Deco tetap kosong.

## Data dan anotasi

Dataset EDA berisi **709 gambar RGB 224 × 224**. Nama folder saat ini hanya memberi kelas gambar; belum menyediakan posisi hewan. Hakim perlu:

- Meninjau label meragukan dan gambar terkait dari EDA sebelum split.
- Membuat bounding box rapat pada **setiap hewan target yang terlihat**, termasuk gambar dengan beberapa hewan. Jangan otomatis memakai seluruh gambar sebagai kotak.
- Memakai urutan kelas tetap: **0 = leopard, 1 = jaguar, 2 = cheetah**, sama pada anotasi, JSON, dan YAML.
- Menyimpan satu `.txt` dengan nama dasar yang sama untuk setiap gambar positif; satu baris untuk setiap objek. Gambar negatif yang sudah diperiksa boleh memakai TXT kosong sesuai kesepakatan proyek. Anotasi yang belum selesai harus dibedakan dari gambar negatif.
- Memeriksa ulang kelas, kelengkapan objek, dan batas kotak melalui overlay pada gambar.

Format label YOLO:

```text
class_id x_center y_center width height
```

Koordinat dinormalisasi **0–1** terhadap ukuran gambar yang dianotasi: `x_center` dan `width` dibagi lebar gambar; `y_center` dan `height` dibagi tinggi gambar. Lebar/tinggi harus positif dan kotak berada dalam gambar. Satu gambar boleh memuat beberapa kelas. [Format resmi](https://docs.ultralytics.com/datasets/detect/).

Split tetap **70% train, 15% validation, 15% test**, seed **42**. Simpan dengan nama `train/val/test`; foto terkait wajib masuk split yang sama. Split dibuat sebelum augmentasi. Jika menambah data atau frame video, pisahkan menurut sumber/video untuk mencegah kebocoran.

## Berkas serah terima Hakim

Data mentah di `dataset/` dipertahankan. Rencana struktur data kerja:

```text
dataset_yolo/
  images/{train,val,test}/
  labels/{train,val,test}/
outputs/preprocessing/
  data.yaml
  data_manifest.csv
  cleaning_log.csv
  class_mapping.json
  preprocessing_config.json
```

`data.yaml` memuat `path`, `train`, `val`, `test`, dan `names`. Pastikan root dataset mengarah ke `dataset_yolo/` saat dijalankan di komputer masing-masing; uji semua path, jangan menganggap path selalu relatif terhadap lokasi YAML. Gunakan nama gambar unik saat menggabungkan folder sumber.

Manifest minimal: `filepath, label_path, split, group_id`, dengan path relatif terhadap root proyek. Satu baris mewakili satu gambar; rincian kelas dan kotak berada di TXT. Nilai `group_id` kosong bukan satu kelompok bersama. Konfigurasi mencatat split aktual, input, dan augmentasi.

## Perangkat dan pengolahan

- Gunakan environment terpisah; **Python 3.11** menjadi saran awal. Siapkan `ultralytics` yang mendukung YOLO26, `torch`/`torchvision` yang cocok dengan perangkat, serta Jupyter/`ipykernel`. Untuk tabel dan visualisasi, gunakan `pandas` dan `matplotlib`. Catat versi final yang berhasil digunakan. [Instalasi resmi](https://docs.ultralytics.com/quickstart/).
- GPU disarankan untuk eksperimen; CPU dapat dipakai untuk pemeriksaan awal. Batch disesuaikan dengan memori perangkat, tanpa menetapkan kebutuhan VRAM wajib. [Pilihan perangkat](https://docs.ultralytics.com/modes/train/).
- Rencana input `imgsz=640`. Gambar sumber tetap disimpan pada resolusi asal; memperbesar 224 ke 640 tidak mengembalikan detail. Jika tersedia, utamakan sumber lebih jelas dan contoh dengan latar/ukuran hewan yang bervariasi.
- Hakim menyiapkan konfigurasi; **Ultralytics menjalankan resize/letterbox, normalisasi, dan augmentasi beserta transformasi kotaknya**. Jangan mengulang normalisasi atau augmentasi pada pipeline terpisah. Augmentasi acak hanya untuk train. [Konfigurasi](https://docs.ultralytics.com/usage/cfg/).

## Rencana modeling Deco

| Pengaturan awal | Rencana |
| --- | --- |
| Model / task | `yolo26n.yaml` / `detect`, `pretrained=False` |
| Input / batch | `imgsz=640` / `batch=8`, turunkan jika memori kurang |
| Epoch / patience / seed | `100` / `20` / `42` |
| Pemilihan model | Validation mAP50–95; catat fitness checkpoint yang dipakai |
| Evaluasi akhir | Test: mAP50, mAP50–95, precision, recall keseluruhan dan per kelas |

Angka di atas merupakan titik awal, bukan hasil atau jaminan cukup. Data terbatas dan latihan dari nol menjadi batas eksperimen; kebutuhan tambahan data atau epoch dinilai melalui validation. Confusion matrix dan contoh kotak prediksi dipakai untuk membahas salah kelas, objek terlewat, serta false positive. Test tidak dipakai untuk tuning. [Evaluasi deteksi](https://docs.ultralytics.com/modes/val/).

Rencana keluaran di `outputs/modeling/yolo26n_baseline/`: `weights/best.pt`, `weights/last.pt`, `results.csv`, `args.yaml`, `test_metrics.json`, dan `confusion_matrix.png`. `best.pt` di sini adalah hasil latihan kelompok dari nol. Tetapkan dan uji lokasi run; jangan mengandalkan folder default. [Checkpoint dan direktori run](https://docs.ultralytics.com/usage/cfg/).

Muat ulang model untuk demo foto/video yang terpisah dari train. Catat threshold confidence dan waktu prediksi bila dibutuhkan. Demo cukup memakai media tersebut; tidak perlu membawa hewan ke kampus. [Prediksi gambar/video](https://docs.ultralytics.com/modes/predict/).

Pembagian tetap: **Dika EDA**, **Hakim pembersihan, anotasi, split, dan konfigurasi pengolahan**, **Deco training, validasi, evaluasi, dan penyimpanan model**. Pelaksanaan mengikuti [kesepakatan kelompok](PEMBAGIAN_TUGAS_DAN_KESEPAKATAN.md).
