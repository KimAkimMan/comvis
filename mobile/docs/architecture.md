# Struktur aplikasi Totol

Struktur per fitur ini memisahkan tampilan, pengaturan aplikasi, dan akses perangkat/model. Fondasi mengikuti pemisahan tanggung jawab UI dan data yang direkomendasikan [panduan arsitektur Flutter](https://docs.flutter.dev/app-architecture/recommendations).

```text
mobile/
  lib/
    main.dart
    app/
      app.dart
      router/app_router.dart
      theme/
        app_colors.dart
        app_typography.dart
        app_theme.dart
    core/
      config/app_config.dart
    shared/
      widgets/scaffold_page.dart
    features/
      home/presentation/home_screen.dart
      about/presentation/about_screen.dart
      photo/
        data/
        domain/
        presentation/
      camera/
        data/
        presentation/
          controllers/
          screens/
          widgets/
      detection/
        domain/
          animal_class.dart
          confidence_threshold.dart
        data/
          models/
          repositories/
          services/
        presentation/
          controllers/
          screens/
          widgets/
      result/
        data/
        presentation/
  assets/
    fonts/
    images/
    models/
  test/
  docs/
  android/
  pubspec.yaml
  pubspec.lock
```

Folder kosong berisi `.gitkeep` agar ikut tersimpan di Git. Tambahkan kelas ketika fitur dikerjakan; belum perlu membuat implementasi kosong untuk setiap calon service. Tiga berkas tema dipindahkan ke `app/theme/` dari lokasi saran awal pada rancangan desain.

## Batas tanggung jawab

| Lokasi | Isi | Aturan |
| --- | --- | --- |
| `main.dart` | Binding Flutter dan titik masuk aplikasi | Tidak memuat model atau meminta izin saat startup |
| `app/` | Komposisi dependency, tema, dan navigasi | Fitur tidak mengimpor titik masuk `main.dart` |
| `core/config/` | Nama produk dan konfigurasi dasar | Tidak menjadi tempat logika fitur |
| `shared/widgets/` | Layout/komponen yang dipakai beberapa fitur | Komponen khusus deteksi tetap di fitur deteksi |
| `features/*/presentation/` | Screen, widget, controller/state Riverpod | Tidak memanggil native plugin atau parser tensor di `build()` |
| `features/*/data/` | Service plugin, DTO, repository | Menyembunyikan detail perangkat dan runtime dari widget |
| `features/*/domain/` | Nilai/aturan yang tidak bergantung pada UI | Tanpa import Flutter dan tanpa akses file/native |

`domain/` digunakan hanya untuk aturan yang diperlukan, seperti mapping kelas dan batas confidence. Lapisan use-case, service locator tambahan, dan generator kode belum diperlukan. Satu repository per kelompok tanggung jawab cukup; hindari meneruskan pemanggilan lewat beberapa kelas yang tidak menambah perilaku.

## Alur data saat fitur diimplementasikan

```text
Interaksi screen
  → controller Riverpod
  → repository
  → service foto / kamera / LiteRT / galeri
  → hasil atau kegagalan terstruktur
  → state controller baru
  → screen dirender ulang
```

Provider Riverpod menjadi tempat memasang dependency dan menggantinya dengan fake untuk test. Gunakan provider tulisan tangan; `build_runner`, `riverpod_generator`, dan `freezed` belum dipasang. Navigasi menggunakan `go_router`. Rute kamera, pratinjau, pemrosesan, dan hasil ditambahkan ketika screen serta datanya tersedia.

Status alur deteksi yang harus dibedakan saat implementasi: `loadingModel`, `ready`, `processing`, `updating`, `success`, `empty`, dan `error`. Kegagalan memuat model berbeda dari deteksi berhasil tanpa objek. Saat threshold berubah, hasil baru menggantikan hasil lama hanya setelah berhasil; kegagalan mempertahankan hasil dan threshold terakhir.

## Pembagian fitur berikutnya

| Fitur | Tanggung jawab implementasi |
| --- | --- |
| `home` | Pintu masuk foto/kamera, status model, tautan tentang |
| `photo` | Pemilih foto, pemulihan pemilihan terputus, metadata/orientasi foto, pratinjau |
| `camera` | Preview kamera, izin, capture foto, pelepasan resource sesuai lifecycle |
| `detection` | Load model, preprocessing, inferensi, parsing, threshold dan pemetaan kotak |
| `result` | Daftar objek, interaksi hasil, render gambar ekspor, simpan eksplisit |
| `about` | Penjelasan penggunaan, keterbatasan prediksi, dan tim |

Domain hasil deteksi yang akan dipakai bersama ditempatkan di `detection/domain/`, bukan diduplikasi oleh fitur hasil. Jangan simpan gambar besar atau tensor dalam parameter URL; rute membawa identitas sesi, sementara state sesi memiliki data sementara.

## Pengujian

Fondasi memeriksa startup/navigasi dan aturan mapping kelas serta confidence. Tambahkan test pemetaan orientasi/letterbox, parser tensor, dan kegagalan service ketika kode tersebut dibuat. Uji widget menggunakan fake repository; pengujian native kamera, izin, penyimpanan, dan model dilakukan pada perangkat Android.
