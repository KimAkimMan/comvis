# Requirements sebelum implementasi fitur

Dokumen ini memisahkan fondasi yang disiapkan dari syarat integrasi yang masih harus dipenuhi. Acuan perilaku dan tampilan tetap [rancangan aplikasi](../../RANCANGAN_DESAIN_APLIKASI.md).

## Lingkungan pengembangan

| Kebutuhan | Acuan proyek |
| --- | --- |
| Flutter / Dart | Batas SDK: Flutter ≥3.47.0 / Dart ≥3.13.0 dan <4.0.0; workstation persiapan memakai Flutter 3.50.4 stable / Dart 3.14.4 |
| Android | Minimum API 24 (Android 7.0); `compileSdk = 37` eksplisit; `targetSdk = 36` dari konfigurasi Flutter 3.50.4 |
| Java | JDK lokal 21; target kompilasi Java/Kotlin aplikasi 17 |
| Toolchain Android | Gradle 9.3.1, Android Gradle Plugin 9.1.1, Kotlin 2.4.10; versi dikunci pada konfigurasi Android |
| Android SDK | SDK lokal `/opt/android-sdk`; tiap anggota mengatur `android/local.properties` sendiri |
| Perangkat | Emulator Android untuk layout; perangkat fisik untuk kamera dan validasi model |
| Penyimpanan | Sediakan beberapa GB ruang kosong untuk cache Flutter/Pub/Gradle dan build; ukur sisa ruang sebelum build |

API minimum 24 mengikuti persyaratan [camera](https://pub.dev/packages/camera) dan [flutter_litert](https://pub.dev/packages/flutter_litert). Versi SDK di atas adalah hasil inspeksi workstation pada 2 Januari 2027, bukan klaim seluruh rangkaian build Android sudah lulus. Jalankan `flutter doctor -v`, periksa lisensi SDK, dan gunakan Android SDK yang dapat ditulis oleh pengguna saat komponen build perlu diunduh.

`compileSdk` 37 ditetapkan karena dependency Android hasil resolusi `permission_handler_android` 14.2.1 memerlukannya. Ini tidak mengubah minimum perangkat atau `targetSdk`. Komponen SDK 37 perlu tersedia sebelum build; plugin Android dapat memicu pemasangannya bila SDK lokal dapat ditulis dan lisensinya diterima.

## Dependency aplikasi

Constraint langsung berada di `pubspec.yaml`; `pubspec.lock` adalah sumber versi hasil resolusi yang harus di-commit. Tambahkan dependency lain hanya setelah ada kebutuhan fitur.

| Dependency | Tujuan |
| --- | --- |
| `flutter_riverpod` | State dan dependency injection per fitur |
| `go_router` | Navigasi antar-screen |
| `material_ui` | Komponen dan tema Material Design, serta delegate lokalisasi bahasa Indonesia (`Locale('id')`) |
| `camera` | Kamera dalam aplikasi dan capture foto |
| `image_picker` | Memilih foto dari pemilih sistem |
| `permission_handler` | Memeriksa status izin kamera dan membuka pengaturan bila perlu |
| `image` | Decode, orientasi, resize/letterbox, dan komposisi gambar ekspor |
| `flutter_litert` | Runtime inferensi `.tflite` di perangkat |
| `gal` | Simpan hasil ke galeri melalui tindakan pengguna |
| `path_provider` | Direktori sementara aplikasi |
| `material_symbols_icons` | Ikon Rounded sesuai rancangan |
| `flutter_test` / `flutter_lints` | Pengujian dan analisis statis |

`flutter_litert` dipilih sebagai penerus resmi `tflite_flutter`; kedua runtime tidak dipasang bersamaan. Pilihan API runtime, akselerator, dan format tensor ditetapkan setelah model asli diuji, sesuai [dokumentasi paket](https://pub.dev/packages/flutter_litert). Tidak ada dependency akun, backend, database, atau riwayat permanen pada tahap ini.

Kode aplikasi memakai `package:material_ui/material_ui.dart`. Pada SDK yang dipakai, import Material bawaan Flutter dan delegate Material lama sudah deprecated; panduan [migrasi resmi material_ui](https://pub.dev/packages/material_ui) menjelaskan pemindahan komponen serta `GlobalMaterialLocalizations.delegates`. `flutter_localizations` tetap hadir sebagai dependency SDK transitif, bukan dependency langsung aplikasi.

## Aset dan izin Android

- Bundel Manrope bobot 400, 500, 600, 700 dan lisensinya di `assets/fonts/`. Font tidak perlu diunduh saat aplikasi berjalan.
- `assets/images/` hanya untuk aset produk/foto contoh yang memang dipakai; dataset training tidak dibundel.
- `assets/models/` menampung artefak inferensi dan metadata; lihat [kontrak model](model-handoff.md). Placeholder bukan model siap pakai.
- Izin kamera diminta ketika pengguna membuka kamera. Sediakan jalur galeri ketika kamera tidak tersedia atau izin ditolak. Kamera tidak menjadi perangkat keras wajib.
- Foto berasal dari pemilih sistem; jangan meminta akses baca seluruh penyimpanan. Pemulihan `retrieveLostData()` harus ditangani ketika fitur galeri dibuat, mengikuti [image_picker](https://pub.dev/packages/image_picker).
- Simpan hasil ke galeri utama, tanpa album khusus. Izin tulis lama dibatasi sampai API 28; Android yang lebih baru mengikuti alur simpan plugin. Tidak ada `requestLegacyExternalStorage` untuk alur ini. Rujuk [gal](https://pub.dev/packages/gal) bila cakupan album berubah.
- Kamera foto tidak memerlukan rekaman suara. Jangan meminta mikrofon atau menambah service kamera di background.
- Ketika kamera diimplementasikan, gunakan `CameraController(enableAudio: false, ...)` agar capture foto tidak mencoba meminta akses audio.

## Kesiapan sebelum integrasi model

- [ ] Deco menyerahkan model `.tflite`, metadata, catatan ekspor, dan hasil referensi.
- [ ] Mapping kelas terverifikasi: `0 leopard`, `1 jaguar`, `2 cheetah`.
- [ ] Ketentuan lisensi model, runtime, font, dan foto diperiksa sebelum distribusi.
- [ ] Preprocessing, tensor input/output, dan postprocessing telah dikonfirmasi dari artefak final.
- [ ] Hasil Python dan Android dibandingkan pada contoh tetap; toleransi dan hasil pembanding dicatat.
- [ ] Ketiadaan/kerusakan model ditampilkan sebagai model tidak tersedia/gagal, tanpa prediksi buatan.

## Kriteria selesai versi foto

- [ ] Galeri → pratinjau → proses → hasil berjalan; pengguna dapat mengganti foto atau kembali.
- [ ] Kamera foto, izin ditolak, izin permanen, dan kamera tidak tersedia mempunyai tindakan pemulihan.
- [ ] Hasil satu objek, beberapa objek, dan tanpa objek benar-benar mengikuti inferensi.
- [ ] Kotak tetap sesuai foto sesudah orientasi, resize, dan letterbox dibalik.
- [ ] Threshold awal 50%, rentang 10–90%, langkah 5%; nilai konsisten pada foto yang sama.
- [ ] Confidence disebut keyakinan model, bukan akurasi keseluruhan.
- [ ] Ekspor hanya gambar dan anotasi prediksi, bukan screenshot seluruh UI. Simpan dilakukan secara eksplisit.
- [ ] Model dibundel dan inferensi berjalan dalam mode pesawat; tidak ada unduhan runtime/model yang wajib saat penggunaan pertama.
- [ ] Lebar 320/360/412, safe area, dan teks 200% tidak memotong tindakan atau informasi.
- [ ] Lifecycle kamera, penggunaan memori, waktu inferensi, dan ekspor diuji pada perangkat fisik.
- [ ] Application ID final dan signing release ditetapkan sebelum APK didistribusikan. Scaffold masih memakai identitas/signing pengembangan.

Deteksi kamera langsung menjadi pekerjaan terpisah setelah alur foto, konsumsi memori, dan performa perangkat tervalidasi.
