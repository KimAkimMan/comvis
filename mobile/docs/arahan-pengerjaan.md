# Arahan Pengerjaan Aplikasi Totol untuk Tiga Anggota

Tanggal: 2 Januari 2027. Dokumen ini membagi **pekerjaan aplikasi Android secara seimbang kepada Dika, Hakim, dan Deco**. Seluruh tugas di bawah berada dalam cakupan pengembangan aplikasi.

Model sedang dibuat dan diperlakukan sebagai paket masukan yang akan diterima aplikasi. Pembuatan dataset, pelatihan, pemilihan, evaluasi, dan ekspor model tidak menjadi tugas dalam pembagian ini. Menghubungkan model yang sudah tersedia ke aplikasi termasuk pekerjaan integrasi.

## 1. Target aplikasi selesai

Alur akhir: **beranda → pilih/ambil foto → pratinjau → deteksi → hasil → simpan**. Aplikasi memiliki halaman Tentang, penanganan gagal, dan APK release yang dapat dipasang serta digunakan offline pada perangkat Android sasaran. Kamera langsung, akun, cloud, dan riwayat permanen berada di luar versi pertama.

Fondasi `mobile/` sudah memiliki tema, font, navigasi beranda/Tentang, dependency, mapping kelas, dan aturan confidence. Fitur foto, kamera, inferensi, serta simpan belum aktif saat dokumen disusun. Semua checklist adalah pekerjaan yang perlu diselesaikan, bukan klaim bahwa fitur sudah berjalan.

Acuan: [rancangan aplikasi](../../RANCANGAN_DESAIN_APLIKASI.md), [arsitektur](architecture.md), [requirements](requirements.md), dan [kontrak model yang akan diterima](model-handoff.md).

## 2. Pembagian rata pekerjaan aplikasi

Setiap anggota memiliki satu bagian alur secara lengkap: **tampilan, logika/service, penanganan gagal, dan pengujian**. Pembagian memperhitungkan kerumitan fitur; jumlah layar tidak dijadikan satu-satunya ukuran beban.

| Anggota | Bagian utama | Batas hasil yang diserahkan |
| --- | --- | --- |
| **Dika** | Beranda, Tentang, galeri, kamera, izin, navigasi, dan sesi input foto | Foto dari galeri/kamera sudah benar orientasinya dan dapat diteruskan ke pratinjau |
| **Hakim** | Pratinjau, layar proses, status model, integrasi runtime, parser hasil, dan controller deteksi | Foto dapat diproses menjadi hasil nyata berisi kelas, confidence, serta kotak pada foto acuan |
| **Deco** | Layar hasil, overlay, interaksi hasil, ekspor/simpan, konfigurasi build, dan APK release | Hasil dapat diperiksa, disimpan sebagai gambar beranotasi, dan digunakan dari APK final |

### Perkiraan beban awal

Poin berikut adalah perkiraan kerumitan relatif untuk perencanaan, bukan jam kerja atau hasil pengukuran. Target awal **20 poin per orang**. Jika pelaksanaan menunjukkan selisih besar, pecah dan alihkan tugas aplikasi yang belum dikerjakan, lalu perbarui pemiliknya pada dokumen.

| Paket kerja | Dika | Poin | Hakim | Poin | Deco | Poin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Beranda, Tentang, tema, router | 4 | Kontrak hasil/repository dan status model | 3 | Layar hasil, overlay, seleksi objek | 5 |
| 2 | Galeri, orientasi, pemulihan foto terputus | 5 | Pratinjau, proses, controller deteksi | 4 | Kontrol threshold hasil dan pemulihan gagal | 3 |
| 3 | Kamera, izin, capture, lifecycle | 6 | Penyesuaian input runtime dan transformasi kotak | 5 | Render ekspor, simpan, kegagalan penyimpanan | 5 |
| 4 | Sesi input dan integrasi navigasi | 2 | Pemuatan runtime, inferensi, parser/postprocessing | 5 | Toolchain, file build bersama, signing, APK | 4 |
| 5 | Test input/UI dan panduan penggunaan | 3 | Test runtime/geometri, pembatalan, performa | 3 | Test hasil/simpan dan petunjuk build/install | 3 |
| **Total** | | **20** | | **20** | | **20** |

## 3. Kontrak bersama sebelum mulai

Sepakati kontrak ini pada awal pengerjaan agar ketiganya dapat bekerja paralel. Hakim menuliskan kontrak hasil dan interface deteksi; Dika menuliskan data foto/sesi; Deco menuliskan kebutuhan tampilan hasil dan ekspor.

| Kontrak | Kesepakatan | Pemilik utama |
| --- | --- | --- |
| Foto input | Identitas sesi, sumber galeri/kamera, referensi file sementara, dimensi foto setelah orientasi | Dika |
| Hasil deteksi | Identitas sesi/foto/model, threshold yang berhasil diterapkan, kelas, confidence 0–1, dan kotak dalam koordinat piksel foto acuan | Hakim |
| Foto acuan | Foto pada resolusi sumber setelah orientasi diperbaiki; hasil tidak memakai koordinat padding tensor atau panel layar | Dika menyerahkan foto; Hakim mengembalikan kotak; Deco merender |
| Controller operasi | Status model, pemrosesan, pembatalan, hasil terakhir, pembaruan threshold, dan respons yang sudah kedaluwarsa | Hakim |
| State hasil | Seleksi objek, status ekspor/simpan, dan pesan penyimpanan; data prediksi tetap berasal dari controller Hakim | Deco |
| Navigasi | Rute membawa identitas sesi; tiap pemilik menyediakan screen bagiannya dan Dika mendaftarkannya pada router | Dika |

Mapping tetap **0 leopard, 1 jaguar, 2 cheetah**. Threshold awal **50%**, rentang **10–90%**, langkah **5%**. Confidence dijelaskan sebagai keyakinan model. UI hasil dan pratinjau memakai threshold dari sesi yang sama.

Pembagian geometri harus jelas: Dika menangani orientasi foto; Hakim menangani konversi foto ke input runtime dan kotak kembali ke foto; Deco menangani pemetaan foto/kotak ke panel layar serta kanvas ekspor. Tidak ada penerapan orientasi atau transformasi yang berulang.

## 4. Arahan Dika — beranda dan input foto

### Kerjakan sekarang sambil menunggu model

- [ ] Buat beranda final: identitas Totol, penjelasan fungsi, foto contoh yang boleh dipakai, status model dari provider Hakim, tombol kamera/galeri, dan tautan Tentang.
- [ ] Lengkapi tema/komponen lintas layar serta halaman Tentang: cara memakai aplikasi, keterbatasan prediksi, penjelasan confidence, tim, dan informasi versi aktual. Semua anggota tetap membuat layar bagiannya sendiri.
- [ ] Implementasikan galeri beserta UI, controller, dan service: pemilih sistem, pembatalan tanpa pesan gagal, pemulihan pemilihan terputus, foto rusak/tidak didukung, serta file sementara.
- [ ] Perbaiki orientasi foto dan sediakan dimensi serta referensi foto acuan sesuai kontrak. Pastikan foto asli pengguna tidak ditimpa.
- [ ] Implementasikan layar kamera, service, dan controller: preview, kamera belakang, capture tanpa audio, flash bila didukung, serta alternatif memilih foto dari galeri.
- [ ] Tangani izin ditolak, ditolak permanen, kamera tidak tersedia, dan tindakan pemulihannya. Hentikan kamera saat halaman ditutup/aplikasi di latar belakang dan siapkan kembali saat dibuka.
- [ ] Kelola sesi input dan daftarkan rute screen Hakim/Deco. Navigasi kembali mengikuti asal foto; proses penggantian foto tidak meninggalkan sesi/file sementara yang tidak dipakai.
- [ ] Uji galeri, orientasi, kamera/lifecycle, navigasi, serta UI pada lebar 320/360/412 dan teks hingga 200%. Catat panduan penggunaan singkat.

### Setelah bagian lain tersambung

- [ ] Hubungkan foto galeri dan kamera ke pratinjau Hakim; periksa kembali hasil → pratinjau → sumber foto. Jika model belum tersedia, input tetap dapat dipilih dan diperiksa.
- [ ] Cocokkan informasi Tentang dengan perilaku APK final, termasuk pemrosesan lokal dan versi yang benar. Bantu uji alur penuh serta perbaiki masalah input/navigasi milik sendiri.

**Selesai ketika:** kedua sumber foto menghasilkan foto acuan yang benar, navigasi berfungsi, izin/lifecycle dapat dipulihkan, dan test serta bukti uji perangkat untuk bagian input tercatat.

## 5. Arahan Hakim — pratinjau dan integrasi deteksi

### Kerjakan sekarang sambil menunggu model

- [ ] Tetapkan domain hasil, interface repository deteksi, kegagalan terstruktur, dan kontrak provider/controller yang dipakai beranda serta layar hasil. Kontrak UI tidak bergantung pada bentuk tensor.
- [ ] Buat layar pratinjau sendiri: foto utuh dengan orientasi benar, threshold, tombol deteksi/ganti foto, serta perilaku kembali. Tombol deteksi mengikuti status kesiapan model.
- [ ] Buat layar/state proses dan controller: model memuat/tidak tersedia/gagal/siap, processing, success, empty, updating, serta error. Bedakan inferensi gagal dari hasil sukses tanpa objek.
- [ ] Kaitkan operasi ke identitas sesi, cegah proses ganda, dan abaikan respons setelah batal atau foto diganti. Sediakan operasi pembaruan threshold untuk dipanggil Deco.
- [ ] Siapkan pengujian controller, parser, dan geometri menggunakan fake repository serta data sintetis di test. Di aplikasi normal, tampilkan status model yang sebenarnya.

### Setelah paket model diterima

- [ ] Periksa kelengkapan paket model sesuai bagian 7. Jika ada yang kurang, catat kebutuhannya kepada penyedia model; pembuatan artefak tersebut tidak masuk tugas aplikasi ini.
- [ ] Bundel dan muat model melalui koordinasi dengan Deco. Implementasikan runtime, pelepasan resource, dan penanganan model hilang/rusak; uji pemuatan serta inferensi dasar pada CPU Android.
- [ ] Ubah foto acuan menjadi input runtime sesuai metadata: ukuran, urutan warna/dimensi, dtype, normalisasi/kuantisasi, resize/letterbox, padding, dan pembulatan yang telah dikonfirmasi.
- [ ] Implementasikan parser serta penanganan skor/NMS sesuai output nyata. Kembalikan kotak ke koordinat foto acuan; jangan menebak bentuk tensor dari nama model.
- [ ] Bandingkan kelas, confidence, dan kotak Android dengan hasil referensi dari artefak yang sama dalam toleransi tercatat. Uji portrait/landscape, EXIF, objek dekat tepi, satu/banyak/tanpa objek, serta perubahan threshold.
- [ ] Pastikan perubahan threshold mengganti hasil/jumlah/daftar/nilai sekaligus setelah berhasil. Jika gagal, hasil lama tetap tersedia, threshold kembali ke nilai terakhir yang berhasil, dan coba lagi mengulang permintaan yang gagal.
- [ ] Ukur waktu proses dan memori, uji inferensi berulang, dan pastikan pekerjaan berat tidak membuat UI macet. Catat perilaku runtime untuk paket APK final.

**Selesai ketika:** pratinjau/proses terhubung ke model yang diterima, hasil nyata cocok dengan referensi, state/pembatalan/threshold konsisten, dan test serta catatan performa tersedia.

## 6. Arahan Deco — hasil, simpan, dan APK

### Kerjakan sekarang sambil menunggu model

- [ ] Samakan versi Flutter tim, periksa JDK/Android SDK yang digunakan, dependency, serta perangkat. Jalankan pemeriksaan dasar dan build APK pengembangan; catat kendala nyata sebelum mengubah konfigurasi.
- [ ] Buat layar hasil sendiri berdasarkan kontrak Hakim: foto utuh, overlay, jumlah objek, ringkasan kelas, daftar nama/confidence, serta kondisi hasil kosong.
- [ ] Buat interaksi daftar/kotak: penomoran konsisten, urutan confidence, warna kelas, seleksi dua arah, label di dalam batas foto, dan pemetaan koordinat ke panel contain.
- [ ] Buat kontrol threshold pada hasil yang memanggil operasi Hakim. Tampilkan hasil lama saat memperbarui dan nonaktifkan simpan; siapkan pesan gagal dan coba lagi. Jangan membuat pipeline inferensi kedua.
- [ ] Buat service render gambar ekspor dan simpan ke galeri, termasuk tindakan simpan eksplisit, cegah tap ganda, izin yang relevan, kegagalan, dan pembersihan file ekspor sementara.
- [ ] Ekspor foto pada resolusi sumber beserta kotak, nomor, nama kelas, dan confidence. Tambahkan footer `Totol — hasil prediksi model` di luar foto dengan menambah tinggi kanvas. Tombol/slider/status bar tidak ikut disimpan dan foto tidak dipotong.
- [ ] Uji layar/overlay/threshold/simpan menggunakan fake dan data sintetis di test. Uji geometri ekspor dengan kotak yang koordinatnya diketahui; periksa lebar sasaran dan teks hingga 200%.

### Setelah hasil nyata tersedia

- [ ] Hubungkan layar ke hasil Hakim; pilihan objek dan penyimpanan menjadi state Deco. Data foto/threshold/prediksi yang disimpan harus sama dengan hasil terakhir yang terlihat. Hasil kosong tidak menyediakan tombol simpan.
- [ ] Pastikan umpan balik berhasil muncul setelah penyimpanan benar-benar selesai; kegagalan menyediakan coba lagi. Periksa overlay dan ekspor pada foto nyata bersama Hakim.
- [ ] Tetapkan application ID, identitas/ikon aplikasi, versi build, dan signing release. Simpan kredensial signing di luar repositori.
- [ ] Bangun APK release, pasang pada Android fisik, dan bersama Dika/Hakim uji penggunaan pertama dalam mode pesawat serta alur lengkap.
- [ ] Tulis cara build/install, revisi aplikasi, identitas model yang dibundel, perangkat yang diuji, lokasi APK, dan keterbatasan aplikasi yang ditemukan.

**Selesai ketika:** hasil nyata dapat diperiksa/disimpan dengan anotasi yang sesuai, kegagalan tertangani, dan APK release beserta petunjuk build/install serta bukti pengujiannya tersedia.

## 7. Paket model sebagai masukan aplikasi

Paket berikut diterima dari pekerjaan model yang sedang berlangsung. Daftar ini adalah **syarat integrasi**, bukan pembagian tugas membuat model kepada salah satu anggota di atas.

| Masukan yang dibutuhkan | Dipakai untuk | Pemeriksa penerimaan |
| --- | --- | --- |
| Model `.tflite`, label, identitas versi/checksum | Bundel dan pemuatan runtime | Hakim; Deco memeriksa bundel APK |
| Metadata input/output serta aturan geometri, skor, kuantisasi, dan NMS | Konversi input dan parser sesuai artefak nyata | Hakim |
| Foto tetap, keluaran referensi dari TFLite yang sama, serta toleransi perbandingan | Verifikasi hasil Android dan posisi kotak | Hakim; Deco memeriksa overlay/ekspor |
| Catatan kompatibilitas runtime, lisensi/distribusi, dan keterbatasan yang sudah tersedia | Memastikan paket dapat digunakan dan informasi aplikasi sesuai | Hakim/Deco; Dika memakai informasi yang terkonfirmasi |

Jika paket belum lengkap, lanjutkan bagian yang independen dan catat integrasi yang tertunda. Foto serta confidence contoh tidak menjadi fallback prediksi aplikasi. Status siap baru muncul setelah runtime berhasil memuat model dan siap dipakai.

## 8. Urutan pengerjaan dan serah terima

| Tahap | Dika | Hakim | Deco | Syarat selesai |
| --- | --- | --- | --- | --- |
| **1. Persiapan** | Kontrak foto/sesi, router | Kontrak hasil/repository/controller | Toolchain, build awal, kebutuhan hasil/ekspor | Kontrak bersama dapat dipakai dan kondisi build tercatat |
| **2. Kerja paralel sekarang** | Beranda, galeri, kamera, Tentang | Pratinjau/proses, state deteksi, test fake | Hasil/overlay, ekspor/simpan, test fake | Bagian aplikasi independen tersedia; pilih/ambil foto → pratinjau bekerja |
| **3. Model diterima** | Sambungkan input dan status beranda | Load, konversi input, inferensi, parser, pembanding | Bundel APK dan sambungkan hasil nyata | Galeri → pratinjau → hasil nyata cocok dengan referensi |
| **4. Lengkapi alur** | Kamera/navigasi/lifecycle | Threshold, gagal/ulang, pembatalan, performa | Interaksi hasil, simpan, gagal/ulang, konfigurasi release | Galeri dan kamera mencapai hasil/simpan beserta pemulihan gagal |
| **5. Paket akhir** | Uji input/UI, panduan penggunaan | Validasi deteksi/runtime pada APK final | Build/install release dan petunjuk teknis | Checklist akhir lulus pada APK yang dibagikan |

Ketergantungan serah terima: **Dika menyerahkan foto acuan ke Hakim; Hakim menyerahkan hasil ke Deco; Deco menyerahkan APK untuk diuji ketiganya**. Dika dan Deco dapat mengembangkan bagian yang memerlukan hasil melalui fake pada test sejak kontrak disepakati. Setiap orang memperbaiki masalah pada bagiannya; pengujian akhir dibagi bersama.

### Kepemilikan file agar tidak bertabrakan

| Lokasi | Pemilik |
| --- | --- |
| `lib/app/`, `lib/shared/widgets/`, seluruh `features/home/`, `features/about/`, `features/photo/`, `features/camera/` | Dika |
| Seluruh `features/detection/`, termasuk screen pratinjau/proses, domain, runtime, dan controller operasi | Hakim |
| Seluruh `features/result/`, `android/`, `tool/`, `pubspec.yaml`, `pubspec.lock`, dan pengaturan identitas aplikasi | Deco |
| `assets/models/` | Hakim memeriksa artefak; Deco menggabungkan deklarasi aset dan memeriksa bundel |
| Test dan catatan fitur | Pemilik fitur masing-masing |

Pemilik screen menyediakan widget/kontraknya; Dika cukup mendaftarkan rute. Penambahan dependency/font/aset dikoordinasikan ke Deco. Ketika kontrak berubah, perbarui pemakai dan test terkait bersama. Untuk selisih beban, alihkan satu paket kecil beserta file dan test-nya secara eksplisit agar tidak ada pemilik ganda.

## 9. Pengujian dan kriteria selesai

Saat implementasi, jalankan dari `mobile/` dengan SDK yang disamakan tim:

```sh
flutter doctor -v
flutter pub get
dart format --output=none --set-exit-if-changed lib test
flutter analyze --no-pub
flutter test --no-pub
flutter build apk --debug
```

Deco menyiapkan APK release melalui `flutter build apk --release` setelah identitas/signing ditetapkan. Ketiganya menguji APK itu. `tool/check.sh` tersedia untuk pemeriksaan dasar; build dan uji native tetap terpisah. Test kontrak saat ini membaca file di `../outputs/`, jadi gunakan checkout repositori lengkap. Perintah ini merupakan arahan kerja dan belum dijalankan saat penyusunan dokumen.

| Checklist akhir | Pelaksana utama | Status |
| --- | --- | --- |
| Galeri/kamera → pratinjau berfungsi; izin, pembatalan picker, lost data, dan foto rusak tertangani | Dika | [ ] |
| Kamera berhenti/pulih sesuai lifecycle; orientasi dan navigasi kembali benar | Dika | [ ] |
| Model hilang/gagal, inferensi gagal, dan hasil kosong dibedakan; tidak ada prediksi buatan | Hakim | [ ] |
| Kelas/confidence/kotak sesuai pembanding; orientasi, letterbox, dan objek tepi benar | Hakim | [ ] |
| Threshold konsisten dan respons kedaluwarsa diabaikan; hasil lama pulih saat pembaruan gagal | Hakim + Deco | [ ] |
| Kotak/daftar/penomoran/seleksi konsisten; satu/banyak/tanpa objek dapat ditampilkan | Deco | [ ] |
| Simpan eksplisit sesuai hasil terlihat, footer di luar foto, sukses/gagal/ulang tertangani | Deco | [ ] |
| Lebar 320/360/412, teks hingga 200%, safe area, dan aksesibilitas layar masing-masing diperiksa | Ketiganya sesuai layar | [ ] |
| Waktu proses/memori dan operasi berulang diperiksa pada perangkat sasaran | Hakim untuk deteksi; Dika untuk kamera; Deco untuk ekspor | [ ] |
| Format, analyzer, test, build release, dan alur nyata lulus dengan bukti tercatat | Ketiganya sesuai bagian | [ ] |
| APK final dapat dipasang dan bekerja offline sejak penggunaan pertama | Deco menyiapkan paket; ketiganya menguji alurnya | [ ] |
| Application ID/signing, informasi aplikasi, petunjuk penggunaan/build/install, dan catatan distribusi lengkap | Deco untuk paket; Dika untuk informasi penggunaan; Hakim untuk runtime | [ ] |

Catat revisi aplikasi, identitas model, perangkat/versi Android, langkah uji, hasil aktual, serta masalah terbuka. Aplikasi dinyatakan selesai setelah alur nyata dan checklist di atas lulus pada paket akhir, tanpa masalah terbuka yang menghentikan alur utama atau merusak kebenaran hasil.
