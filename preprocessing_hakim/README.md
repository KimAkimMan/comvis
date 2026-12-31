# Preprocessing Hakim

Implementasi bagian Hakim berada pada 02_preprocessing_hakim.ipynb dan folder ini. Dataset mentah, hasil EDA, notebook Dika, notebook Deco, serta dokumen pembagian tugas dipertahankan.

## Isi

- annotations.json menyimpan keputusan penggunaan dan koordinat piksel setiap hewan target pada seluruh 709 gambar sumber.
- related_groups.json mencatat tinjauan 16 pasangan EDA serta hubungan visual tambahan untuk mencegah kebocoran antarsplit.
- pipeline.py menjalankan validasi sumber, pembersihan, pengelompokan, split, ekspor, dan audit pemuatan ulang.
- visuals.py membuat overlay, grafik, contoh augmentasi Ultralytics, serta ringkasan serah terima.
- test_pipeline.py menguji geometri, format label, integritas input, split, ekspor, dan pemuatan ulang menggunakan data sintetis terpisah.

## Pemakaian notebook di Colab

Jalankan cell berurutan pada koneksi Colab yang telah disiapkan. Sel pertama memasang dependensi yang belum tersedia. Konfigurasi kernel dan koneksi tidak diubah. Tidak ada mount Drive, penggantian driver, pengunduhan bobot, atau training model.

Folder proyek yang memuat dataset/, outputs/eda/, serta preprocessing_hakim/ harus tersedia pada runtime. Pada VS Code yang memakai kernel Colab, pilih folder dataset, outputs, dan preprocessing_hakim pada Explorer lokal, klik kanan, lalu pilih **Upload to Colab**. Tunggu seluruh unggahan selesai. Koneksi kernel tidak memindahkan folder lokal secara otomatis.

Cell lokasi memeriksa direktori kerja beserta induknya, /content, /content/comvis, /content/drive/MyDrive/comvis, dan folder unggahan sampai dua tingkat di bawah /content. Ketiga folder input harus berada di bawah root yang sama. PROJECT_ROOT dapat diisi bila lokasi proyek berbeda. Gunakan path runtime Linux ketika tersambung ke Colab, misalnya /content/comvis. Path Windows pada komputer lokal tidak dapat digunakan sebagai path server.

Jika muncul FileNotFoundError pada bagian lokasi, periksa daftar berkas yang disebutkan, selesaikan unggahan, lalu jalankan ulang bagian 2. Jika ada beberapa salinan proyek pada folder unggahan, tentukan PROJECT_ROOT secara eksplisit. Notebook tidak melakukan mount Drive atau unggahan tanpa interaksi pengguna.

Semua preprocessing inti dan pemeriksaan dataloader dapat dijalankan pada CPU. GPU yang tersedia tetap dapat digunakan untuk modeling Deco setelahnya.

## Berkas serah terima

Dataset kerja berada pada dataset_yolo/images/{train,val,test}/ serta dataset_yolo/labels/{train,val,test}/. Manifest, log pembersihan, pemetaan kelas, konfigurasi, YAML portabel, dan laporan audit berada pada outputs/preprocessing/.

Urutan kelas tetap 0 leopard, 1 jaguar, dan 2 cheetah. Target split 70/15/15 dan seed 42 diterapkan sebelum augmentasi. RGB serta resolusi sumber dipertahankan. Ultralytics menjalankan resize/letterbox, normalisasi /255, dan transformasi train beserta kotak saat runtime.

Pemuat load_handoff(root_proyek) mengaudit hasil dan membuat YAML runtime absolut di folder temporer. Gunakan nilai data, train_args, serta evaluation_args yang dikembalikan pemuat pada notebook modeling. YAML tersimpan tetap portabel dan path manifest relatif terhadap root proyek.

## Pengulangan dan perbaikan anotasi

Run ulang memakai manifest tersimpan. Jika anotasi, keputusan penggunaan, grup sumber, atau pengaturan split diubah, jalankan notebook dengan REBUILD_SPLIT=True untuk menerbitkan versi data baru. Fingerprint input baru disimpan bersama hasil. Eksperimen modeling perlu mencatat versi dataset yang digunakannya.

Koordinat anotasi memakai x1, y1, x2, y2 dalam piksel setelah orientasi EXIF. Kotak harus berluas positif dan berada dalam gambar. Gunakan satu objek untuk setiap hewan target. Jangan mengubah hash sumber ketika mengedit kotak pada gambar yang sama.

Status negative hanya berlaku jika verified_negative bernilai true dan daftar objek kosong. Gambar yang belum dianotasi tidak diperlakukan sebagai negatif. Seluruh gambar terpilih pada versi awal ini adalah gambar positif.

Ekspor dibangun pada direktori staging. Pipeline hanya mengganti dataset_yolo yang memiliki marker kepemilikan Hakim. Folder tanpa marker dipertahankan untuk melindungi berkas pengguna yang sudah ada.

## Pengujian

Jalankan python -m unittest preprocessing_hakim.test_pipeline -v dari root proyek. Notebook juga menjalankan pengujian ini pada bagian akhir.

Lingkungan uji lokal memakai Python 3.12.16, Pillow 13.0.0, PyYAML 6.0.5, Ultralytics 8.4.268, dan PyTorch 2.16.0 CPU. Paket utama Colab yang sudah ada dipakai saat tersedia. Versi runtime sebenarnya dicatat dalam environment.json dan ultralytics_loader_audit.json.

## Batas hasil

Anotasi serta keputusan visual dibuat oleh asisten dan belum diverifikasi manusia atau ahli taksonomi. Format serta integritas yang valid tidak menjamin seluruh kelas atau kotak sudah tepat secara semantik. Kasus hewan tertutup, bertumpuk, dan foto beresolusi rendah masih dapat memerlukan perbaikan.

Pengelompokan foto terkait bersifat konservatif. Metadata fotografer, sumber asli, lisensi, dan seluruh kemungkinan turunan gambar belum tersedia. Hubungan lain masih dapat terlewat. Watermark dan latar cutout yang dipertahankan berpotensi menimbulkan bias sumber.

Eksekusi pada koneksi Colab GPU pengguna belum dilakukan oleh asisten. Notebook serta dataloader diperiksa pada lingkungan lokal CPU tanpa menjalankan training atau mengubah notebook modeling.
