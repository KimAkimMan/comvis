# Pembagian Tugas dan Kesepakatan Proyek Computer Vision

Proyek ini bertujuan membuat model klasifikasi gambar dengan tiga kelas: **leopard, jaguar, dan cheetah**. Setiap gambar yang digunakan memiliki satu label utama.

Dokumen ini menjadi acuan pekerjaan kelompok sebelum notebook dibangun. Seluruh notebook dan keluaran yang disebutkan di bawah merupakan **rencana pekerjaan**, bukan hasil yang sudah tersedia.

## 1. Pembagian Anggota dan Notebook

| Anggota | Tanggung jawab | Nama notebook | Hasil utama |
| --- | --- | --- | --- |
| Dika | Exploratory Data Analysis (EDA) | `01_eda_dika.ipynb` | Pemahaman kondisi dataset dan daftar temuan |
| Hakim | Preprocessing | `02_preprocessing_hakim.ipynb` | Data terpilih, split, pemetaan label, dan pipeline pengolahan |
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

Hakim menetapkan indeks angka untuk ketiga kelas dan menyimpannya dalam `class_mapping.json`. Deco menggunakan pemetaan yang sama saat training, evaluasi, dan prediksi. Urutan label tidak dibuat ulang secara mandiri di notebook modeling.

Dataset mentah dipertahankan. Pembersihan dilakukan dengan mengeluarkan gambar dari daftar data yang digunakan atau membuat salinan data kerja, sehingga keputusan pembersihan tetap dapat ditelusuri.

## 3. Dika — EDA

### Tujuan dan input

Memahami kondisi dataset mentah serta menjelaskan masalah yang perlu ditangani pada tahap preprocessing. Inputnya adalah gambar dan struktur folder pada `dataset/`.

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

Menyiapkan data dan pipeline pengolahan yang dapat langsung digunakan untuk modeling. Inputnya adalah dataset mentah, inventaris gambar, dan temuan EDA dari Dika.

### Pekerjaan

| Langkah | Yang dikerjakan | Hasil yang disiapkan |
| --- | --- | --- |
| Meninjau temuan EDA | Memeriksa ulang gambar yang ditandai Dika | Keputusan dipakai, dikeluarkan, atau diperbaiki labelnya beserta alasan |
| Membersihkan data | Menangani gambar rusak, tidak relevan, duplikat, dan label yang dapat dipastikan keliru | Daftar data yang layak digunakan dan catatan pembersihan |
| Menetapkan label | Menyeragamkan nama kelas dan indeks angka | Satu pemetaan kelas untuk seluruh proses |
| Menangani kelompok terkait | Mengidentifikasi salinan, turunan foto, atau gambar dari sumber yang sangat berkaitan jika informasinya tersedia | Kelompok gambar yang tidak boleh tersebar ke split berbeda |
| Membagi dataset | Membuat train, validation, dan test setelah pembersihan | Pembagian data yang tetap dan dapat digunakan ulang |
| Menyiapkan input | Menetapkan konversi RGB, ukuran input, metode resize, dan normalisasi sesuai model | Pipeline pengolahan dan konfigurasinya |
| Menyiapkan augmentasi | Memilih dan mengimplementasikan transformasi yang sesuai | Pipeline augmentasi khusus data train |
| Memeriksa hasil | Memeriksa jumlah data, distribusi kelas per split, dan contoh hasil pengolahan | Bukti bahwa data siap diserahkan kepada Deco |

### Kesepakatan split dan pengolahan

- Target awal pembagian adalah **70% train, 15% validation, dan 15% test**, dari data yang lolos pembersihan.
- Seed awal adalah **42** dan dicatat pada konfigurasi. Seed membantu pengulangan proses; acuan pembagian akhirnya tetap daftar split yang disimpan.
- Proporsi kelas dijaga melalui stratifikasi sepanjang memungkinkan. Kelompok gambar terkait tetap utuh dalam satu split, walaupun persentase akhirnya sedikit berbeda dari target.
- Duplikat ditangani sebelum split. Jika beberapa versi gambar tetap dipertahankan, semua versinya ditempatkan pada split yang sama.
- Split dibuat dari gambar asli yang terpilih, sebelum augmentasi. Setiap gambar yang digunakan memiliki tepat satu label dan satu split.
- Augmentasi acak hanya diterapkan pada train. Contoh awal yang dapat diperiksa adalah flip horizontal, rotasi ringan, dan zoom ringan. Parameter akhirnya dicatat oleh Hakim.
- Validation dan test memakai pengolahan input yang deterministik, tanpa augmentasi acak.
- Jika ada statistik atau transformasi yang perlu dipelajari dari data, proses penyesuaiannya hanya memakai train.

Hakim dan Deco menyepakati arsitektur awal, ukuran input, urutan kanal, serta normalisasi sebelum pipeline difinalisasi. Misalnya, ukuran `224 × 224` dapat digunakan bila sesuai model yang dipilih; angka ini belum menjadi keputusan arsitektur.

### Batas tanggung jawab

Hakim bertanggung jawab atas **rancangan dan implementasi preprocessing serta augmentasi**. Hakim tidak memilih model terbaik berdasarkan hasil training atau menyusun evaluasi model akhir.

Augmentasi boleh dijalankan saat training di notebook Deco menggunakan pipeline yang disiapkan Hakim. Gambar hasil augmentasi tidak wajib disimpan satu per satu. Jika diperlukan agar fungsi dapat dipakai lintas notebook, Hakim dapat menyediakan satu modul Python pendukung; jumlah notebook tetap tiga.

### Keluaran dan kriteria selesai

- `02_preprocessing_hakim.ipynb`: proses pembersihan, split, pengolahan input, augmentasi, dan pemeriksaan hasil.
- `outputs/preprocessing/cleaning_log.csv`: gambar yang ditinjau atau diubah penggunaannya, keputusan, label lama/baru bila relevan, dan alasan.
- `outputs/preprocessing/data_manifest.csv`: daftar final gambar yang digunakan beserta label dan split.
- `outputs/preprocessing/class_mapping.json`: hubungan nama kelas dan indeks label.
- `outputs/preprocessing/preprocessing_config.json`: seed, rasio dan jumlah split aktual, ukuran input, normalisasi, serta parameter augmentasi.
- Implementasi pipeline yang dapat digunakan ulang oleh Deco, melalui fungsi pendukung bila diperlukan.

Preprocessing selesai ketika Deco dapat memuat data dan pipeline yang diserahkan tanpa mengulang keputusan pembersihan atau membuat pembagian data baru.

## 5. Deco — Modeling

### Tujuan dan input

Membangun, melatih, memilih, mengevaluasi, dan menyimpan model klasifikasi tiga kelas. Inputnya adalah manifest, pemetaan kelas, konfigurasi, dan pipeline dari Hakim.

### Pekerjaan

| Langkah | Yang dikerjakan | Hasil yang dijelaskan |
| --- | --- | --- |
| Memuat data | Menggunakan manifest dan pipeline dari Hakim | Jumlah data per split, bentuk input, dan kesesuaian label |
| Menentukan model | Memilih arsitektur dan menjelaskan alasannya | Rancangan model untuk tiga kelas |
| Menetapkan training | Menentukan loss, optimizer, learning rate, batch size, dan epoch | Konfigurasi eksperimen yang tercatat |
| Melatih model | Menjalankan training dan memantau validation | Riwayat loss dan metrik train/validation |
| Memilih model | Menggunakan hasil validation serta checkpoint; early stopping bila diperlukan | Model terbaik dengan kriteria pemilihan yang jelas |
| Mengevaluasi akhir | Menggunakan test setelah pilihan model dan pengaturan final ditetapkan | Metrik akhir dan confusion matrix |
| Menganalisis kesalahan | Menampilkan contoh prediksi benar/salah dan kelas yang sering tertukar | Penjelasan kekuatan serta keterbatasan model |
| Menyimpan dan memuat ulang | Menyimpan model lalu mencoba prediksi setelah model dimuat kembali | Model yang dapat digunakan kembali dengan input dan label yang benar |

### Kesepakatan eksperimen dan evaluasi

- Transfer learning, misalnya menggunakan **MobileNetV2**, menjadi saran awal. Arsitektur dan framework akhirnya dipilih Deco serta dikoordinasikan dengan Hakim.
- Train digunakan untuk pelatihan; validation untuk memilih model dan pengaturan; test untuk evaluasi akhir.
- Test tidak digunakan untuk memilih arsitektur, epoch, learning rate, atau pengaturan lain.
- Kriteria model terbaik ditetapkan dan dicatat sebelum membandingkan hasil eksperimen.
- Hasil evaluasi mencakup accuracy, precision, recall, F1-score per kelas, macro F1, dan confusion matrix.
- Grafik training dan validation serta contoh salah prediksi dibahas dalam notebook. Analisis kesalahan prediksi tetap menjadi pekerjaan Deco.
- Format model mengikuti framework yang dipilih, misalnya `.keras` untuk Keras. Simpan informasi input dan pemetaan label bersama model.
- Prediksi setelah model dimuat ulang menggunakan pengolahan yang sama dengan evaluasi, tanpa augmentasi acak.

### Batas tanggung jawab

Deco memakai split dan pemetaan kelas yang sudah ditetapkan Hakim. Deco tidak membersihkan ulang dataset atau mengubah augmentasi secara diam-diam. Jika eksperimen memerlukan perubahan pipeline, perubahan dikoordinasikan dengan Hakim dan dicatat.

Pastikan normalisasi diterapkan pada satu tempat yang disepakati. Jika model sudah memiliki lapisan pengolahan input, pipeline dari Hakim harus disesuaikan agar pengolahan tidak diterapkan dua kali.

### Keluaran dan kriteria selesai

- `03_modeling_deco.ipynb`: training, validasi, evaluasi, analisis kesalahan, dan contoh prediksi.
- Model terbaik tersimpan di `outputs/modeling/`, dengan format sesuai framework.
- `outputs/modeling/training_history.csv`: riwayat metrik training dan validation.
- `outputs/modeling/test_metrics.json`: hasil evaluasi akhir, termasuk metrik per kelas.
- `outputs/modeling/confusion_matrix.png`: visualisasi hasil klasifikasi pada test.
- Catatan arsitektur, konfigurasi eksperimen terpilih, kebutuhan input, dan lokasi pemetaan label.

Modeling selesai ketika model terbaik tersimpan, evaluasi akhir terdokumentasi, dan model berhasil dimuat ulang untuk memprediksi satu gambar dengan nama kelas yang benar.

## 6. Kesepakatan Serah Terima

| Dari → ke | Yang diserahkan | Yang harus dapat dilakukan penerima |
| --- | --- | --- |
| Dika → Hakim | Notebook EDA, inventaris gambar, dan daftar temuan | Mengetahui kondisi data dan gambar yang perlu diperiksa |
| Hakim → Deco | Manifest, catatan pembersihan, pemetaan kelas, konfigurasi, dan implementasi pipeline | Memuat train/validation/test dan memulai modeling |
| Deco → kelompok | Notebook modeling, model tersimpan, hasil evaluasi, dan cara prediksi | Menjelaskan hasil proyek dan menggunakan model kembali |

Kolom minimal `data_manifest.csv` disepakati sebagai berikut.

| Kolom | Isi |
| --- | --- |
| `filepath` | Lokasi gambar relatif terhadap root proyek |
| `class_name` | `leopard`, `jaguar`, atau `cheetah` |
| `label_id` | Indeks angka sesuai `class_mapping.json` |
| `split` | `train`, `validation`, atau `test` |
| `group_id` | Identitas kelompok sumber/duplikat jika tersedia; boleh kosong bila tidak diketahui |

Path tidak memakai alamat pribadi komputer anggota. Contoh path relatif: `dataset/AFRICAN LEOPARD/001.jpg`. File tersebut hanya contoh penulisan path, bukan pernyataan bahwa gambar itu sudah lolos pemeriksaan.

## 7. Urutan Pengerjaan dan Koordinasi

1. **Dika menyelesaikan EDA.** Temuan dan inventaris menjadi dasar pekerjaan Hakim.
2. **Hakim dan Deco menyepakati kebutuhan input model.** Deco dapat memilih rancangan awal sambil menunggu preprocessing selesai.
3. **Hakim menyelesaikan preprocessing.** Split dan pemetaan kelas disimpan sebagai acuan bersama.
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
- [ ] Hakim mencatat keputusan pembersihan dan memastikan setiap gambar terpilih memiliki satu label serta satu split.
- [ ] Split, seed, pemetaan kelas, konfigurasi, dan pipeline pengolahan tersedia untuk Deco.
- [ ] Gambar terkait tidak tersebar antar-split dan augmentasi acak hanya diterapkan pada train.
- [ ] Deco memakai keluaran preprocessing tanpa membuat split atau pemetaan kelas baru.
- [ ] Model dipilih berdasarkan validation dan evaluasi akhir dilakukan pada test.
- [ ] Model terbaik, riwayat training, metrik per kelas, dan confusion matrix tersimpan.
- [ ] Model berhasil dimuat ulang untuk melakukan prediksi dengan preprocessing dan nama kelas yang benar.
