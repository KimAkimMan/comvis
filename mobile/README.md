# Totol — aplikasi Android

Fondasi Flutter untuk deteksi leopard, jaguar, dan cheetah dari foto. Tahap ini menyiapkan struktur per fitur, dependency, tema, navigasi dasar, aset, konfigurasi Android, dan kontrak kelas/confidence. Kamera, pemilihan foto, inferensi, serta penyimpanan hasil belum diimplementasikan.

Mulai dari [arsitektur](docs/architecture.md), [requirements](docs/requirements.md), dan [serah terima model](docs/model-handoff.md). Acuan visual ada di [rancangan aplikasi](../RANCANGAN_DESAIN_APLIKASI.md) dan [gambar desain](../desain-aplikasi/).

Pembagian kerja aplikasi secara seimbang untuk Dika, Hakim, dan Deco, urutan implementasi sambil menunggu model, serta kriteria aplikasi selesai tersedia pada [arahan pengerjaan](docs/arahan-pengerjaan.md).

## Menjalankan fondasi

Jalankan dari root repositori:

```sh
cd mobile
flutter doctor -v
flutter pub get
flutter analyze
flutter test
flutter devices
flutter run -d <id-perangkat-android>
```

`flutter devices` memberikan ID untuk perintah terakhir. `flutter pub get` dan build pertama memerlukan jaringan untuk mengambil dependency. Simpan `pubspec.lock` di Git agar versi yang dipakai kelompok sama. Versi dependency aktual tersedia di berkas tersebut.

Untuk memeriksa format sebelum commit:

```sh
dart format --output=none --set-exit-if-changed lib test
```

Seluruh pemeriksaan dasar dapat dijalankan sekaligus dari `mobile/`:

```sh
sh tool/check.sh
```

Skrip tersebut menjalankan `pub get`, pemeriksaan format, analyzer, dan test. Pastikan `flutter` serta `dart` dari SDK Flutter yang sama tersedia di `PATH`; proyek belum memakai FVM. Pada persiapan scaffold, analyzer bersih dan empat test lulus. Build APK dan perilaku native tetap diperiksa terpisah.

Target utama adalah Android. Direktori platform bawaan Flutter lainnya masih disimpan; plugin dan alur aplikasi pada platform tersebut belum menjadi cakupan pengujian.

## Sebelum fitur deteksi

1. Lengkapi model `.tflite` hasil training kelompok dan metadata pada [kontrak model](docs/model-handoff.md). Berkas `.pt` training tidak dimuat langsung oleh aplikasi.
2. Cocokkan preprocessing dan output Android dengan contoh keluaran referensi Python.
3. Implementasikan alur galeri → pratinjau → deteksi → hasil, kemudian kamera foto dan simpan hasil.
4. Uji pada perangkat Android fisik, termasuk izin ditolak, aplikasi kembali dari background, foto miring, dan mode pesawat.

Deteksi kamera langsung, login, cloud, dan riwayat permanen berada di luar versi pertama. Status siap mendeteksi hanya boleh muncul setelah model berhasil dimuat.
