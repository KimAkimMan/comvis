# Pembagian Tugas dan Kesepakatan Proyek Computer Vision

Proyek ini bertujuan membuat model **deteksi objek** untuk **leopard, jaguar, dan cheetah**. Model menghasilkan kotak pembatas dan kelas setiap hewan target; satu gambar dapat berisi beberapa objek.

Model yang dipilih adalah **YOLO26n detection dari nol**, menggantikan rencana MobileNetV2. Detail anotasi, perangkat, dan konfigurasi awal ada di [kebutuhan YOLO](KEBUTUHAN_YOLO.md). EDA sudah tersedia; preprocessing deteksi dan modeling masih berupa rencana dengan cell Python kosong.

## 1. Pembagian Anggota dan Notebook

| Anggota | Tanggung jawab | Nama notebook | Hasil utama |
| --- | --- | --- | --- |
| Dika | Exploratory Data Analysis (EDA) | `01_eda_dika.ipynb` | Pemahaman kondisi dataset dan daftar temuan |
| Hakim | Preprocessing | `02_preprocessing_hakim.ipynb` | Data terpilih, anotasi bounding box, split, dan konfigurasi pengolahan |
| Deco | Modeling | `03_modeling_deco.ipynb` | Model terlatih, evaluasi, dan model tersimpan |

Alur kerja: **dataset mentah → EDA Dika → preprocessing Hakim → modeling Deco**.

Masing-masing notebook wajib memuat tujuan, input, langkah kerja, hasil, dan kesimpulan. Penjelasan hasil ditulis dalam sel Markdown agar notebook dapat dipahami tanpa penjelasan lisan dari pembuatnya.

## 2. Dataset dan Penamaan Kelas

Dataset saat dokumen disusun berada di folder `dataset/`, dengan pemetaan nama sebagai berikut.

| Folder sumber | Nama kelas yang digunakan bersama |
| --- | --- |
| `dataset/AFRICAN LEOPARD/` | `leopard` |
| `dataset/JAGUAR/` | `jaguar` |
| `dataset/CHEETAH/` | `cheetah` |

Indeks disepakati: **0 = leopard, 1 = jaguar, 2 = cheetah**. Hakim menyimpannya dalam `class_mapping.json` dan `data.yaml`. Deco menggunakan urutan yang sama saat training, evaluasi, dan prediksi. Label folder merupakan informasi kelas awal, bukan anotasi posisi objek.

Dataset mentah dipertahankan. Pembersihan dilakukan dengan mengeluarkan gambar dari daftar data yang digunakan atau membuat salinan data kerja, sehingga keputusan pembersihan tetap dapat ditelusuri.

## 3. Dika — EDA

### Tujuan dan input

Memahami kondisi dataset mentah serta menjelaskan masalah yang perlu ditangani pada tahap preprocessing. Inputnya adalah gambar dan struktur folder pada `dataset/`. EDA yang sudah dikerjakan tetap menjadi dasar pemeriksaan; anotasi bounding box menjadi tugas Hakim.

### Pekerjaan

| Langkah | Yang dikerjakan | Hasil yang dijelaskan |
| --- | --- | --- |
| Mengenali dataset | Memeriksa struktur folder, nama kelas, dan sumber dataset jika diketahui | Gambaran isi dataset dan asal data |
| Menghitung distribusi | Menghitung jumlah gambar setiap kelas dan total gambar | Tabel, grafik, dan pembahasan keseimbangan kelas |
| Menampilkan sampel | Menampilkan beberapa gambar dari setiap kelas | Variasi pose, objek, latar belakang, dan pencahayaan |
| Memeriksa karakteristik | Mencatat lebar, tinggi, rasio gambar, format, dan mode warna | Variasi input yang perlu diakomodasi preprocessing |
| Memeriksa potensi masalah | Menandai gambar tidak terbaca, duplikat, buram, tidak relevan, atau berlabel meragukan | Daftar temuan beserta contoh dan alasan |
| Menyimpulkan EDA | Menghubungkan temuan dengan kebutuhan pengolahan | Rekomendasi yang diserahkan kepada Hakim |

### Batas tanggung jawab

Dika **menemukan, mendokumentasikan, dan menjelaskan**. Dika tidak melakukan pembersihan final, mengubah label dataset, membagi train/validation/test, membuat augmentasi, atau melatih model.

Temuan visual merupakan bahan pemeriksaan, bukan keputusan otomatis untuk membuang gambar. Contohnya, gambar yang terlihat gelap ditandai dan dijelaskan terlebih dahulu.

### Keluaran dan kriteria selesai

- `01_eda_dika.ipynb`: analisis, visualisasi, dan kesimpulan EDA.
- `outputs/eda/image_inventory.csv`: inventaris gambar beserta kelas, ukuran, format, mode warna, dan status keterbacaannya.
- `outputs/eda/temuan_eda.csv`: daftar gambar yang perlu ditinjau, jenis masalah, alasan, dan rekomendasi. Jika tidak ditemukan masalah, hal tersebut tetap dicatat dalam notebook.

EDA selesai ketika kondisi data dapat dipahami dan Hakim dapat menindaklanjuti temuannya tanpa harus menebak masalah yang dimaksud.

## 4. Hakim — Preprocessing

### Tujuan dan input

Menyiapkan dataset beranotasi dan konfigurasi pengolahan yang dapat digunakan untuk deteksi YOLO. Inputnya adalah dataset mentah, inventaris gambar, dan temuan EDA dari Dika.

### Pekerjaan

| Langkah | Yang dikerjakan | Hasil yang disiapkan |
| --- | --- | --- |
| Meninjau temuan EDA | Memeriksa ulang gambar yang ditandai Dika | Keputusan dipakai, dikeluarkan, atau diperbaiki labelnya beserta alasan |
| Membersihkan data | Menangani gambar rusak, tidak relevan, duplikat, dan label yang dapat dipastikan keliru | Daftar data yang layak digunakan dan catatan pembersihan |
| Menetapkan label | Menyeragamkan nama kelas dan indeks angka | Satu pemetaan kelas untuk seluruh proses |
| Membuat anotasi | Memberi bounding box pada setiap hewan target dan memeriksa overlay | TXT YOLO dengan kelas dan koordinat kotak yang benar |
| Menangani kelompok terkait | Mengidentifikasi salinan, turunan foto, atau gambar dari sumber yang sangat berkaitan jika informasinya tersedia | Kelompok gambar yang tidak boleh tersebar ke split berbeda |
| Membagi dataset | Membuat train, validation, dan test setelah pembersihan | Pembagian data yang tetap dan dapat digunakan ulang |
| Menyiapkan input | Menetapkan RGB, ukuran input, resize/letterbox, dan normalisasi melalui Ultralytics | Konfigurasi yang dipakai Deco tanpa pengolahan ganda |
| Menyiapkan augmentasi | Memilih transformasi train yang mengubah gambar dan kotak secara konsisten | Konfigurasi augmentasi Ultralytics khusus train |
| Memeriksa hasil | Memeriksa jumlah data, distribusi kelas per split, dan contoh hasil pengolahan | Bukti bahwa data siap diserahkan kepada Deco |

### Kesepakatan split dan pengolahan

- Target awal pembagian adalah **70% train, 15% validation, dan 15% test**, dari data yang lolos pembersihan.
- Seed awal adalah **42** dan dicatat pada konfigurasi. Seed membantu pengulangan proses; acuan pembagian akhirnya tetap daftar split yang disimpan.
- Proporsi kelas dijaga melalui stratifikasi sepanjang memungkinkan. Kelompok gambar terkait tetap utuh dalam satu split, walaupun persentase akhirnya sedikit berbeda dari target.
- Duplikat ditangani sebelum split. Jika beberapa versi gambar tetap dipertahankan, semua versinya ditempatkan pada split yang sama.
- Split dibuat dari gambar asli yang terpilih, sebelum augmentasi. Setiap gambar memiliki satu split, dengan nol atau lebih objek beranotasi. Gambar negatif harus sudah ditinjau, bukan anotasi yang belum selesai.
- Augmentasi acak hanya diterapkan pada train. Contoh awal yang dapat diperiksa adalah flip horizontal, rotasi ringan, dan zoom ringan. Parameter akhirnya dicatat oleh Hakim.
- Validation dan test memakai pengolahan input yang deterministik, tanpa augmentasi acak.
- Jika ada statistik atau transformasi yang perlu dipelajari dari data, proses penyesuaiannya hanya memakai train.

Model yang disepakati adalah **YOLO26n detection dari nol**, dengan rencana `imgsz=640` dan input RGB. Data sumber 224 × 224 tetap disimpan pada resolusi asal; pembesaran tidak menambah detail. Hakim dan Deco menyepakati konfigurasi Ultralytics agar gambar dan kotak tetap selaras.

### Batas tanggung jawab

Hakim bertanggung jawab atas **pembersihan, anotasi, split, dan konfigurasi preprocessing serta augmentasi**. Hakim tidak memilih model terbaik berdasarkan hasil training atau menyusun evaluasi model akhir.

Ultralytics menjalankan pengolahan dan augmentasi saat training di notebook Deco sesuai konfigurasi Hakim. Tidak perlu mengekspor gambar augmentasi atau membuat pipeline MobileNet terpisah. Jika diperlukan, modul pendukung boleh ditambahkan; jumlah notebook tetap tiga.

### Keluaran dan kriteria selesai

- `02_preprocessing_hakim.ipynb`: pembersihan, anotasi, split, konfigurasi pengolahan, dan pemeriksaan hasil.
- `dataset_yolo/images/{train,val,test}/` dan `dataset_yolo/labels/{train,val,test}/`: gambar kerja dan TXT anotasi.
- `outputs/preprocessing/data.yaml`: lokasi dataset, split, dan pemetaan kelas untuk YOLO.
- `outputs/preprocessing/cleaning_log.csv`: gambar yang ditinjau atau diubah penggunaannya, keputusan, label lama/baru bila relevan, dan alasan.
- `outputs/preprocessing/data_manifest.csv`: daftar final gambar, path TXT anotasi, split, dan kelompok sumber.
- `outputs/preprocessing/class_mapping.json`: hubungan nama kelas dan indeks label.
- `outputs/preprocessing/preprocessing_config.json`: seed, rasio dan jumlah split aktual, ukuran input, normalisasi, serta parameter augmentasi.
- Konfigurasi Ultralytics yang dapat digunakan ulang oleh Deco, beserta bukti audit anotasi dan path.

Preprocessing selesai ketika Deco dapat memuat data dan pipeline yang diserahkan tanpa mengulang keputusan pembersihan atau membuat pembagian data baru.

## 5. Deco — Modeling

### Tujuan dan input

Membangun, melatih, memilih, mengevaluasi, dan menyimpan model deteksi tiga kelas. Inputnya adalah dataset beranotasi, `data.yaml`, manifest, pemetaan kelas, dan konfigurasi dari Hakim.

### Pekerjaan

| Langkah | Yang dikerjakan | Hasil yang dijelaskan |
| --- | --- | --- |
| Memuat data | Menggunakan data.yaml, anotasi, manifest, dan konfigurasi Hakim | Jumlah gambar/objek per split, bentuk input, dan kesesuaian label |
| Menentukan model | Menyiapkan YOLO26n detection dari nol untuk tiga kelas | Arsitektur dan konfigurasi input |
| Menetapkan training | Mencatat loss deteksi, optimizer, learning rate, batch size, dan epoch | Konfigurasi eksperimen yang tercatat |
| Melatih model | Menjalankan training dan memantau validation | Riwayat loss dan metrik train/validation |
| Memilih model | Menggunakan hasil validation serta checkpoint; early stopping bila diperlukan | Model terbaik dengan kriteria pemilihan yang jelas |
| Mengevaluasi akhir | Menggunakan test setelah pilihan model dan pengaturan final ditetapkan | Metrik akhir dan confusion matrix |
| Menganalisis kesalahan | Menampilkan kotak prediksi, salah kelas, objek terlewat, dan false positive | Penjelasan kekuatan serta keterbatasan model |
| Menyimpan dan memuat ulang | Menyimpan model lalu mencoba prediksi setelah model dimuat kembali | Model yang dapat digunakan kembali dengan input dan label yang benar |

### Kesepakatan eksperimen dan evaluasi

- Model yang dipilih adalah **YOLO26n detection dari nol**: `yolo26n.yaml` dengan `pretrained=False`. Implementasinya menjadi tugas Deco; saat ini pilihan tersebut baru dicatat sebagai rencana.
- Train digunakan untuk pelatihan; validation untuk memilih model dan pengaturan; test untuk evaluasi akhir.
- Test tidak digunakan untuk memilih arsitektur, epoch, learning rate, atau pengaturan lain.
- Kriteria awal adalah validation mAP50–95; catat fitness yang digunakan untuk checkpoint terbaik sebelum membandingkan hasil eksperimen.
- Hasil evaluasi deteksi mencakup mAP50, mAP50–95, precision dan recall keseluruhan/per kelas, serta confusion matrix deteksi dengan objek terlewat dan false positive.
- Grafik training dan validation serta contoh salah prediksi dibahas dalam notebook. Analisis kesalahan prediksi tetap menjadi pekerjaan Deco.
- Simpan checkpoint hasil training lokal sebagai `weights/best.pt` dan `weights/last.pt`, beserta konfigurasi input dan pemetaan label. Checkpoint hasil latihan dari nol berbeda dari bobot pretrained sebagai titik awal.
- Prediksi setelah model dimuat ulang menggunakan pengolahan yang sama dengan evaluasi, tanpa augmentasi acak.

### Batas tanggung jawab

Deco memakai split dan pemetaan kelas yang sudah ditetapkan Hakim. Deco tidak membersihkan ulang dataset atau mengubah augmentasi secara diam-diam. Jika eksperimen memerlukan perubahan pipeline, perubahan dikoordinasikan dengan Hakim dan dicatat.

Gunakan pengolahan Ultralytics sesuai konfigurasi Hakim. Jangan menambahkan normalisasi atau augmentasi terpisah yang menggandakan proses atau membuat kotak tidak sesuai gambar.

### Keluaran dan kriteria selesai

- `03_modeling_deco.ipynb`: training, validasi, evaluasi, analisis kesalahan, dan contoh prediksi.
- Run disimpan di `outputs/modeling/yolo26n_baseline/`, termasuk `weights/best.pt`, `weights/last.pt`, dan `args.yaml`.
- `results.csv` di folder run: riwayat metrik training dan validation.
- `test_metrics.json` di folder run: hasil evaluasi akhir, termasuk metrik per kelas.
- `confusion_matrix.png` di folder run: visualisasi hasil deteksi pada test.
- Catatan arsitektur, konfigurasi eksperimen terpilih, kebutuhan input, dan lokasi pemetaan label.

Modeling selesai ketika model terbaik tersimpan, evaluasi akhir terdokumentasi, dan model berhasil dimuat ulang untuk menghasilkan kotak, nama kelas, dan confidence pada gambar/video terpisah dari train.

## 6. Kesepakatan Serah Terima

| Dari → ke | Yang diserahkan | Yang harus dapat dilakukan penerima |
| --- | --- | --- |
| Dika → Hakim | Notebook EDA, inventaris gambar, dan daftar temuan | Mengetahui kondisi data dan gambar yang perlu diperiksa |
| Hakim → Deco | Dataset beranotasi, data.yaml, manifest, catatan pembersihan, pemetaan kelas, dan konfigurasi | Memuat train/val/test dan memulai modeling |
| Deco → kelompok | Notebook modeling, model tersimpan, hasil evaluasi, dan cara prediksi | Menjelaskan hasil proyek dan menggunakan model kembali |

Kolom minimal `data_manifest.csv` disepakati sebagai berikut.

| Kolom | Isi |
| --- | --- |
| `filepath` | Lokasi gambar kerja relatif terhadap root proyek |
| `label_path` | Lokasi TXT anotasi relatif terhadap root proyek; kelas dan kotak per objek berada di sini |
| `split` | `train`, `val` (validation), atau `test` |
| `group_id` | Identitas kelompok sumber/duplikat jika tersedia; boleh kosong bila tidak diketahui |

Path manifest tidak memakai alamat pribadi komputer anggota. Contoh: `dataset_yolo/images/train/leopard_001.jpg`, dipasangkan dengan `dataset_yolo/labels/train/leopard_001.txt`. Ini hanya contoh penamaan, bukan keluaran yang sudah dibuat. Path root dalam konfigurasi YOLO diselesaikan dan diuji saat runtime pada komputer masing-masing.

## 7. Urutan Pengerjaan dan Koordinasi

1. **Dika menyelesaikan EDA.** Temuan dan inventaris menjadi dasar pekerjaan Hakim.
2. **Hakim dan Deco menyepakati kebutuhan input model.** Deco dapat memilih rancangan awal sambil menunggu preprocessing selesai.
3. **Hakim menyelesaikan preprocessing.** Anotasi, split, pemetaan kelas, dan data.yaml disimpan sebagai acuan bersama.
4. **Deco melakukan training dan validasi.** Jika ada kebutuhan perubahan data atau pipeline, koordinasikan dengan Hakim.
5. **Deco menetapkan model final lalu mengevaluasinya pada test.** Hasilnya dibahas bersama untuk laporan atau presentasi.

Perubahan yang memengaruhi anggota lain, seperti label, split, ukuran input, atau augmentasi, wajib dicatat dan diberitahukan di dalam kelompok. Jika manifest berubah, hasil eksperimen yang memakai versi lama diberi keterangan dan tidak dicampur tanpa penjelasan.

## 8. Kesepakatan Bersama

- Pembagian tetap: **Dika EDA, Hakim preprocessing, Deco modeling**.
- Jumlah notebook utama tetap **tiga**. CSV, JSON, gambar grafik, modul fungsi bila diperlukan, dan model merupakan file pendukung.
- Setiap notebook dapat dijalankan dari awal dengan input atau file serah terima yang dijelaskan, tanpa bergantung pada variabel dari sesi notebook anggota lain.
- Setiap anggota mencatat dependensi, lokasi input/output, dan konfigurasi yang diperlukan untuk mengulang pekerjaannya.
- Angka, grafik, metrik, dan kesimpulan yang dilaporkan berasal dari hasil pengerjaan sebenarnya.
- Kasus yang belum pasti, seperti label yang meragukan atau sumber gambar yang tidak diketahui, dicatat apa adanya.
- Dokumen ini menjadi acuan awal. Perubahan teknis yang diperlukan dapat dilakukan melalui koordinasi kelompok dan diperbarui dalam dokumentasi.

## 9. Checklist Penyelesaian

- [ ] Dika menyelesaikan distribusi kelas, sampel gambar, karakteristik input, daftar temuan, dan kesimpulan EDA.
- [ ] Hakim mencatat pembersihan, memeriksa anotasi setiap hewan target, dan memastikan setiap gambar memiliki satu split.
- [ ] Dataset YOLO, data.yaml, split, seed, pemetaan kelas, dan konfigurasi pengolahan tersedia untuk Deco.
- [ ] Gambar terkait tidak tersebar antar-split dan augmentasi acak hanya diterapkan pada train.
- [ ] Deco memakai keluaran preprocessing tanpa membuat split atau pemetaan kelas baru.
- [ ] Model dipilih berdasarkan validation dan evaluasi akhir dilakukan pada test.
- [ ] Model terbaik, riwayat training, metrik per kelas, dan confusion matrix tersimpan.
- [ ] Model berhasil dimuat ulang untuk melakukan prediksi dengan preprocessing dan nama kelas yang benar.
