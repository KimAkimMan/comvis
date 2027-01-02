# Font Manrope lokal

Empat font statis di folder ini digunakan langsung oleh deklarasi `fonts` pada `pubspec.yaml`, agar tipografi aplikasi tersedia tanpa unduhan saat runtime.

| Berkas | Bobot |
| --- | --- |
| `Manrope-Regular.ttf` | 400 |
| `Manrope-Medium.ttf` | 500 |
| `Manrope-SemiBold.ttf` | 600 |
| `Manrope-Bold.ttf` | 700 |

Sumber: keluarga [Manrope pada repositori resmi Google Fonts](https://github.com/google/fonts/tree/main/ofl/manrope), berkas variable `Manrope[wght].ttf`. Font statis dibuat pada 2 Januari 2027 menggunakan fontTools 4.69.1 dengan axis `wght` masing-masing 400, 500, 600, dan 700; axis lain, bila ada, memakai nilai default sumber. Tidak ada perubahan desain glyph yang disengaja.

Hak cipta sumber: **Copyright 2018 The Manrope Project Authors**. Lisensi **SIL Open Font License 1.1** disertakan utuh di [OFL.txt](OFL.txt). Pertahankan pemberitahuan hak cipta dan lisensi ketika font dibundel atau didistribusikan.

fontTools hanya diperlukan untuk menghasilkan ulang aset ini, bukan dependency aplikasi Flutter. Saat memperbarui font, ambil kembali sumber resmi beserta lisensinya, buat empat bobot yang sama, lalu periksa layout pada teks yang diperbesar.
