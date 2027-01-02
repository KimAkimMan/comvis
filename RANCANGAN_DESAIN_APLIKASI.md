# Rancangan Desain Aplikasi Totol

Versi 1.0 · 2 Januari 2027 · Acuan Figma dan Flutter Android.

Dokumen ini menetapkan rancangan produk, bukan laporan fitur yang sudah selesai. Saat penyusunan, `mobile/` masih berisi template Flutter. **Totol** adalah nama kerja; jika kelompok menggantinya, ubah nama tersebut pada dokumen, Figma, dan aplikasi secara bersamaan.

## 1. Ringkasan produk

Totol membantu pengguna mendeteksi **leopard, jaguar, dan cheetah** dari foto galeri atau kamera. Pengguna melihat posisi setiap hewan, nama kelas, dan confidence. Satu foto dapat berisi beberapa hewan dan beberapa kelas.

| Keputusan | Acuan |
| --- | --- |
| Platform utama | Android dengan Flutter |
| Bahasa | Bahasa Indonesia, sentence case |
| Pengguna utama | Pengguna umum dan kelompok yang mendemonstrasikan proyek |
| Pemrosesan | Dirancang berjalan di perangkat setelah model tersedia |
| Tema | Terang pada layar umum; gelap khusus area kamera |
| Input | Galeri dan kamera belakang |
| Navigasi | Beranda dan alur deteksi bertingkat, tanpa bottom navigation |
| Penyimpanan | Hanya melalui tindakan eksplisit pengguna |

Ruang lingkup utama: beranda, ambil atau pilih foto, pratinjau, pemrosesan, hasil deteksi, simpan hasil, dan tentang aplikasi. **Deteksi kamera langsung adalah tahap lanjutan**, sesudah deteksi foto dan performa perangkat tervalidasi.

Login, akun, riwayat permanen, sinkronisasi cloud, feed sosial, peta satwa, serta video unggahan berada di luar versi ini. Tidak perlu membuat tab atau tombol untuk fitur tersebut.

### Aturan hasil model

- Mapping kelas tetap `0 = leopard`, `1 = jaguar`, `2 = cheetah`.
- Nama tampilan tetap `Leopard`, `Jaguar`, `Cheetah`.
- Satu kotak mewakili satu objek. Hasil bukan satu kelas untuk seluruh gambar.
- Confidence adalah skor keyakinan model terhadap prediksi tersebut; jangan menamainya akurasi keseluruhan atau kepastian identifikasi.
- Seluruh angka pada mockup diberi anotasi Figma **Data contoh desain**, bukan hasil evaluasi model.
- Status **Siap mendeteksi** hanya tampil setelah model berhasil dimuat.

## 2. Arah visual

**Konsep: catatan pengamatan satwa yang ringkas dan modern.** Foto menjadi pusat pengalaman, didampingi bidang putih, teks biru gelap, dan aksen biru petroleum. Identitas berasal dari pola totol dan bentuk kotak deteksi.

Prinsip visual:

1. **Foto dominan.** Hewan dan kotak hasil mudah dilihat, tidak tertutup panel berlebihan.
2. **Satu tindakan utama per tahap.** Buka kamera di beranda, deteksi di pratinjau, simpan di hasil.
3. **Informasi tertata.** Utamakan jarak dan garis pemisah; gunakan kartu hanya bila perlu mengelompokkan isi.
4. **Warna memiliki arti tetap.** Kelas yang sama selalu memakai warna yang sama. Nama dan nomor tetap tersedia agar warna bukan satu-satunya petunjuk.
5. **Status memberi arah.** Jelaskan apa yang terjadi dan tindakan pemulihannya.

Identitas awal: wordmark **Totol** dengan tanda tiga totol kecil. Pakai tanda pada beranda, ikon aplikasi, dan tentang; jangan mengulangnya sebagai pola besar di seluruh layar. Gunakan wordmark saja sampai aset logo final tersedia.

Hindari gradient dekoratif, neon, latar dedaunan ramai, bayangan tebal, kartu bertumpuk, dan ikon hewan kartun. Teks rata kiri; perataan tengah hanya untuk status kosong atau gagal yang berdiri sendiri.

## 3. Design tokens

Nama token harus sama maknanya pada Figma dan Flutter. Token berikut menggantikan tema ungu bawaan template.

### 3.1 Warna

| Token Figma | HEX | Penggunaan |
| --- | --- | --- |
| `color/bg/canvas` | `#F3F6F7` | Latar layar umum |
| `color/bg/surface` | `#FFFFFF` | Panel, dialog, lembar bawah |
| `color/text/primary` | `#1B2D33` | Judul dan teks utama |
| `color/text/secondary` | `#526770` | Penjelasan dan metadata |
| `color/action/primary` | `#155B61` | Tombol utama, pilihan aktif |
| `color/action/pressed` | `#10474C` | Tombol utama saat ditekan |
| `color/action/soft` | `#E4EFF0` | Latar pilihan dan informasi ringan |
| `color/border/subtle` | `#D5DFE3` | Garis pemisah |
| `color/border/control` | `#71848D` | Outline kontrol yang perlu terlihat jelas |
| `color/status/success` | `#226343` | Status berhasil |
| `color/status/warning` | `#8A4B00` | Teks peringatan |
| `color/status/warning-bg` | `#FFF1DD` | Latar peringatan |
| `color/status/error` | `#B42318` | Pesan gagal |
| `color/status/error-bg` | `#FEECE9` | Latar pesan gagal |
| `color/control/disabled-bg` | `#E2E8EB` | Tombol nonaktif |
| `color/control/disabled-text` | `#526770` | Teks tombol nonaktif |
| `color/camera/base` | `#08151B` | Latar kamera dan pembatas foto |
| `color/camera/scrim` | `#08151B` pada 80% | Latar kontrol di atas kamera |

Teks tombol utama putih. Tombol sekunder memakai teks `action/primary` dan outline `border/control`. Garis `border/subtle` hanya untuk pemisah; jangan menjadi satu-satunya batas kontrol interaktif.

### 3.2 Warna kelas

| Kelas | Token | HEX | Contoh label |
| --- | --- | --- | --- |
| Leopard | `color/class/leopard` | `#155B61` | `1 · Leopard 92%` |
| Jaguar | `color/class/jaguar` | `#9C5B14` | `2 · Jaguar 87%` |
| Cheetah | `color/class/cheetah` | `#6A4C93` | `3 · Cheetah 90%` |

Warna kelas sama pada kotak, label, dan penanda daftar. Warna tidak menunjukkan peringkat confidence. Label memakai latar solid dan teks putih; kotak mendapat garis putih tipis tambahan agar tetap terlihat pada foto.

### 3.3 Tipografi

Gunakan **Manrope** sebagai satu keluarga font, bobot 400, 500, 600, dan 700. Jika font belum tersedia saat wireframe, Roboto boleh dipakai sementara dengan anotasi. Semua layar final harus memakai Manrope. Font final direncanakan dibundel di aplikasi.

| Text style | Ukuran / line height | Bobot | Penggunaan |
| --- | --- | --- | --- |
| `type/brand` | 28 / 36 | 700 | Wordmark beranda |
| `type/display` | 30 / 38 | 700 | Judul utama beranda |
| `type/title` | 24 / 32 | 700 | Judul isi layar |
| `type/section` | 18 / 26 | 600 | Judul bagian |
| `type/body` | 16 / 24 | 400 | Penjelasan |
| `type/body-strong` | 16 / 24 | 600 | Nama objek dan nilai penting |
| `type/label` | 14 / 20 | 600 | Tombol dan label kontrol |
| `type/caption` | 12 / 18 | 500 | Metadata dan label kotak |

Letter spacing `0`. Hindari judul kapital semua. Angka confidence memakai font yang sama tanpa tambahan monospace.

### 3.4 Spacing, ukuran, dan bentuk

| Token / komponen | Nilai logical pixel |
| --- | --- |
| `space/1`, `space/2`, `space/3` | 4, 8, 12 |
| `space/4`, `space/5`, `space/6` | 16, 20, 24 |
| `space/8`, `space/10` | 32, 40 |
| Margin horizontal layar | 20 |
| Jarak antarbagian | 24 |
| Padding panel | 16 |
| App bar | Tinggi 56, di luar inset sistem |
| Tombol | Tinggi minimum 52, radius 12 |
| Area sentuh | Minimum 48 × 48 |
| Ikon umum | 24 × 24 |
| Panel foto | Radius 20 |
| Label deteksi | Radius 6 |
| Lembar bawah | Radius atas 24 |
| Outline kontrol | 1.5 |
| Bayangan panel biasa | Tidak ada |

Pill hanya untuk badge pendek. Gunakan **Material Symbols Rounded** sebagai satu keluarga ikon, dengan weight konsisten. Jangan mencampurkan emoji dan ikon 3D.

## 4. Frame dan layout Android

- Frame utama **360 × 800**; pembanding **320 × 720** dan **412 × 915**.
- Ukuran tersebut termasuk area sistem. Pisahkan layer status bar dan navigation bar, beri anotasi `Inset contoh`; aplikasi memakai inset perangkat sebenarnya.
- Grid: 4 kolom, margin 20, gutter 16. Teks dan tombol umumnya memenuhi lebar konten.
- Konten dapat di-scroll vertikal. Pada layar lebih lebar, batasi konten teks/form pada 480 dan pusatkan. Kamera boleh memenuhi layar.
- Bar tindakan bawah di luar area scroll, padding horizontal 20 dan vertikal 12, ditambah safe area bawah.
- Jika teks membesar, komponen bertambah tinggi. Jangan memotong label atau pesan.
- Tidak ada bottom navigation karena alur utama berasal dari satu beranda.
- Mode awal portrait; layar tetap harus dapat disusun ulang saat ruang vertikal berkurang.

## 5. Alur dan navigasi

```text
Beranda
  ├─ Pilih foto → Pemilih foto sistem → Pratinjau
  │                                      └─ Deteksi foto → Memproses → Hasil
  ├─ Buka kamera → Kamera
  │                 ├─ Ambil foto → Pratinjau → Memproses → Hasil
  │                 └─ Pilih foto → Pemilih foto sistem → Pratinjau
  └─ Tentang aplikasi → Tentang

Hasil → Simpan hasil → Konfirmasi singkat
Hasil → Foto lain → Beranda
```

| Layar / kejadian | Perilaku kembali |
| --- | --- |
| Kamera | Beranda, kamera dihentikan |
| Pratinjau dari galeri beranda | Beranda |
| Pratinjau dari kamera atau galeri kamera | Kamera |
| Memproses | Pratinjau; hasil proses yang dibatalkan diabaikan |
| Hasil | Pratinjau foto yang sama |
| Tentang | Beranda |
| Pemilih foto dibatalkan | Layar asal tanpa pesan gagal |

Model dimuat saat aplikasi dibuka. Beranda tetap terlihat; pengguna dapat memilih foto, tetapi `Deteksi foto` baru aktif setelah model siap. Tidak perlu onboarding beberapa halaman atau splash tambahan yang menunda pengguna.

## 6. Rancangan setiap layar

### 6.1 Beranda

**Tujuan:** menjelaskan fungsi aplikasi dan menyediakan input foto.

Urutan atas ke bawah:

1. Header: wordmark `Totol` kiri; ikon informasi kanan, semantic label `Tentang aplikasi`.
2. Judul `Deteksi kucing besar`.
3. Deskripsi `Temukan leopard, jaguar, dan cheetah di fotomu.`
4. Satu foto satwa dengan rasio 4:3 dan radius 20, bukan carousel.
5. Caption `Contoh tampilan deteksi` bila ada overlay contoh.
6. Badge model: memuat, siap, atau belum tersedia.
7. Tombol utama `Buka kamera`, lalu tombol sekunder `Pilih foto`, jarak 12.
8. Catatan `Hasil deteksi adalah perkiraan model.`

Foto beranda boleh dipotong untuk komposisi. Jika ada kotak contoh, koordinatnya mengikuti foto setelah crop. Pada layar pendek, foto boleh menjadi 16:9 agar tindakan tetap mudah ditemukan; seluruh isi tetap dapat di-scroll.

```text
┌────────────────────────────────┐
│ Totol                      (i) │
│                                │
│ Deteksi kucing besar           │
│ Temukan leopard, jaguar,       │
│ dan cheetah di fotomu.         │
│                                │
│ ┌────────────────────────────┐ │
│ │                            │ │
│ │      Foto satwa 4:3        │ │
│ │                            │ │
│ └────────────────────────────┘ │
│ Contoh tampilan deteksi        │
│ [Siap mendeteksi]              │
│                                │
│ [        Buka kamera         ] │
│ [         Pilih foto         ] │
│ Hasil adalah perkiraan model.  │
└────────────────────────────────┘
```

### 6.2 Kamera

**Tujuan:** membidik dan mengambil foto; deteksi langsung menyusul.

- Preview memenuhi layar, kontrol mengikuti safe area.
- Atas: tombol `Tutup`, judul `Kamera`, kontrol `Lampu kilat`. Status lampu Auto/On/Off bila didukung; nonaktif bila tidak tersedia.
- Bawah: `Pilih foto` kiri dan shutter tengah di atas scrim. Kamera belakang menjadi default; tidak perlu ganti kamera pada versi awal.
- Shutter: lingkaran luar 76, lingkaran dalam 60, semantic label `Ambil foto`.
- Petunjuk: `Pastikan hewan terlihat jelas di dalam bingkai.`
- Setelah shutter, buka pratinjau. Foto tidak otomatis disimpan ke galeri.
- Kamera berhenti saat halaman ditutup atau aplikasi masuk latar belakang. Saat kembali, tampilkan `Menyiapkan kamera…` sampai siap.

**Varian tahap lanjutan — deteksi langsung:** kotak dan label berada di atas preview. Status berupa `Memuat model…`, `Mencari hewan…`, atau `2 objek terdeteksi`. Jumlah objek mengacu ke frame yang terlihat, bukan akumulasi. Frame tanpa hewan bukan error.

Tidak ada animasi dekoratif pada gerak kotak. Snapshot memakai gambar asli, lalu deteksi foto dijalankan ulang agar hasil dapat diperiksa.

### 6.3 Pratinjau foto

**Tujuan:** memeriksa input dan batas confidence sebelum deteksi.

- App bar: kembali dan `Pratinjau foto`.
- Foto utuh, orientasi dan rasio asli, mode contain. Ruang kosong memakai `camera/base`; tanpa crop paksa atau filter.
- Area foto maksimum 360 tinggi pada frame utama, mengikuti ruang yang tersedia.
- Bantuan `Foto jelas membantu model mengenali hewan.`
- Kontrol `Batas confidence`, nilai awal rancangan **50%**. Nilai ini usulan UI, bukan hasil tuning model.
- Slider 10–90%, langkah 5%; angka terlihat di kanan label.
- Bantuan slider `Nilai lebih tinggi menampilkan lebih sedikit prediksi.`
- Tombol bawah utama `Deteksi foto`, sekunder `Ganti foto`.
- `Ganti foto` membuka sumber yang sama: pemilih galeri untuk input galeri, kamera untuk foto kamera.

Threshold yang dipakai harus sama pada pratinjau dan hasil foto tersebut. Jika nilai awal berubah setelah validasi, perbarui dokumen, Figma, dan Flutter bersama.

### 6.4 Memproses

**Tujuan:** memberi umpan balik tanpa membuat progres palsu.

- Pertahankan foto dan layout pratinjau.
- Indikator indeterminate, judul `Mendeteksi hewan…`, deskripsi `Foto sedang diproses di perangkat.`
- Tombol utama menjadi `Memproses…`, nonaktif, disertai indikator kecil.
- Tindakan teks `Kembali` membawa pengguna ke pratinjau; hasil yang datang sesudah pembatalan diabaikan.
- Tidak ada persen progres, estimasi waktu, atau kotak sebelum prediksi tersedia.
- Tampilkan hasil segera setelah siap, tanpa penundaan buatan.

### 6.5 Hasil deteksi

**Tujuan:** memperlihatkan posisi dan rincian setiap prediksi.

Urutan konten:

1. App bar: kembali dan `Hasil deteksi`.
2. Foto utuh dan overlay, mode contain seperti pratinjau.
3. Ringkasan `2 objek terdeteksi`.
4. Ringkasan kelas, misalnya `Leopard 1` dan `Jaguar 1`.
5. Daftar objek: nomor, nama kelas, confidence.
6. Kontrol `Batas confidence` dengan slider yang sama seperti pratinjau.
7. Catatan `Confidence menunjukkan keyakinan model pada prediksi, bukan kepastian identifikasi.`
8. Bar bawah: `Simpan hasil` utama dan `Foto lain` sekunder.

Saat slider dilepas, perbarui hasil memakai foto yang sama. Pertahankan hasil terakhir dengan status `Memperbarui hasil…`, nonaktifkan simpan, kemudian terapkan threshold, overlay, daftar, dan jumlah sekaligus. Jangan mengasumsikan semua prediksi confidence rendah selalu tersedia untuk sekadar difilter.

Jika pembaruan gagal, pertahankan hasil lama dan kembalikan slider ke threshold terakhir yang berhasil diterapkan. Tampilkan `Hasil belum berhasil diperbarui` dengan tindakan `Coba lagi`; tindakan itu mengulang threshold yang tadi diminta. `Simpan hasil` kembali aktif untuk hasil lama yang terlihat, kecuali hasil tersebut kosong. Saat percobaan ulang berlangsung, simpan kembali nonaktif.

Aturan daftar dan seleksi:

- Urutkan prediksi baru dari confidence tertinggi; beri nomor 1, 2, dan seterusnya. Nomor berlaku lokal untuk hasil tersebut.
- Nomor harus sama pada label, daftar, serta ekspor.
- Tap baris memilih kotaknya; tap kotak memilih baris dan menggulir daftar bila perlu.
- Pilihan aktif memakai outline tambahan dan latar `action/soft` pada baris; warna kelas tetap.
- Zoom interaktif tidak termasuk versi awal.

Aturan kotak:

- Garis kelas 2 logical pixel dengan pembatas putih 1; radius 4.
- Label `1 · Leopard 92%`: `type/caption`, padding horizontal 8, vertikal 4, warna kelas solid, teks putih.
- Letakkan label di atas kotak. Jika keluar area foto, pindahkan ke dalam sisi atas. Jika label bertabrakan, geser vertikal tetap di dalam area foto.
- Koordinat memperhitungkan orientasi, resize, dan letterbox. Ruang kosong panel bukan bagian koordinat foto.
- Satu objek mendapat satu kotak; jangan memakai seluruh foto sebagai kotak.

Contoh isi mockup, **bukan hasil model**:

| Objek | Kelas | Confidence |
| --- | --- | --- |
| 1 | Leopard | 92% |
| 2 | Jaguar | 87% |

Gunakan foto yang benar-benar sesuai isi contoh. Jika aset dua kelas tidak tersedia, buat contoh satu objek dan sesuaikan seluruh jumlah serta label.

**Hasil kosong:** foto tanpa kotak, judul `Belum ada hewan terdeteksi`, penjelasan `Coba foto yang lebih jelas atau turunkan batas confidence.` Threshold tetap aktif; tombol utama `Pilih foto lain` membuka pemilih galeri, sekunder `Buka kamera` membuka kamera. Tidak ada tombol simpan hasil kosong. Jangan menulis `Akurasi 0%` atau menyimpulkan hewan pasti tidak ada.

### 6.6 Tentang aplikasi

- App bar kembali dan `Tentang Totol`.
- Wordmark dan `Deteksi leopard, jaguar, dan cheetah dari foto.`
- `Cara menggunakan`: pilih atau ambil foto, jalankan deteksi, periksa hasil.
- `Tentang hasil`: prediksi dapat keliru; satu foto bisa memuat beberapa objek; confidence bukan akurasi keseluruhan.
- `Pemrosesan foto`: `Deteksi dirancang berjalan di perangkat. Foto hanya disimpan saat kamu memilih Simpan hasil.` Copy ini wajib dicocokkan dengan implementasi sebelum rilis.
- `Tim proyek`: Dika — EDA; Hakim — preprocessing; Deco — modeling.
- Versi aplikasi berasal dari build. Versi model hanya ditampilkan jika metadatanya tersedia; jangan membuat angka versi palsu.

## 7. State, izin, dan error

Kondisi berikut harus memiliki varian Figma. Pesan dekat dengan tindakan yang terdampak.

| Kondisi | Teks utama | Perilaku / pemulihan |
| --- | --- | --- |
| Model dimuat | `Menyiapkan deteksi…` | Badge beranda; foto masih dapat dipilih |
| Model tidak tersedia | `Deteksi belum tersedia` | `Model belum tersedia di aplikasi ini.` Input dapat diperiksa, tetapi tombol deteksi nonaktif |
| Model gagal dimuat | `Model belum berhasil dimuat` | `Coba muat ulang untuk mulai mendeteksi.` Tombol `Coba lagi` |
| Kamera dimulai | `Menyiapkan kamera…` | Preview gelap dan indikator |
| Sebelum izin kamera | `Izinkan akses kamera` | `Kamera digunakan untuk mengambil foto hewan.` `Lanjutkan` membuka dialog sistem; alternatif `Pilih foto` |
| Izin ditolak | `Kamera belum diizinkan` | `Izinkan kamera` bila masih dapat meminta; alternatif `Pilih foto` |
| Izin ditolak permanen | `Aktifkan izin kamera` | `Izinkan kamera melalui pengaturan aplikasi.` `Buka pengaturan` dan `Pilih foto` |
| Kamera tidak tersedia | `Kamera tidak dapat dibuka` | `Coba lagi atau pilih foto dari galeri.` |
| Foto rusak / tidak didukung | `Foto tidak dapat dibuka` | `Pilih foto JPG atau PNG yang dapat dibuka.` Tombol `Pilih foto lain` |
| Inferensi gagal | `Foto belum berhasil diproses` | Pertahankan input; `Coba lagi` dan `Ganti foto` |
| Hasil kosong | `Belum ada hewan terdeteksi` | Foto dan threshold tetap terlihat |
| Hasil diperbarui | `Memperbarui hasil…` | Simpan nonaktif sampai hasil baru siap |
| Pembaruan hasil gagal | `Hasil belum berhasil diperbarui` | Hasil dan threshold kembali ke versi terakhir yang berhasil; `Coba lagi` mengulang nilai yang diminta |
| Penyimpanan berjalan | `Menyimpan…` | Cegah tap ganda |
| Penyimpanan berhasil | `Hasil tersimpan` | Snackbar hanya setelah operasi berhasil |
| Penyimpanan gagal | `Hasil belum tersimpan` | Snackbar dengan `Coba lagi` |

Dialog izin Android dan pemilih foto adalah UI sistem. Di Figma, beri label **Referensi UI sistem**; jangan membuatnya tampak sebagai komponen bermerek Totol. Jangan meminta akses penuh penyimpanan bila pemilih foto sistem sudah cukup.

Tidak ada banner kehilangan internet untuk deteksi lokal. Jika model akhirnya perlu diunduh, tambahkan alur unduhan dan offline sebelum desain dinyatakan final.

## 8. Komponen Figma

Gunakan master components dan instance; jangan menggambar ulang kontrol yang sama.

| Komponen | Properti / variant |
| --- | --- |
| `Brand/Wordmark` | `Size=Default,Compact` |
| `Navigation/AppBar` | `Theme=Light,Camera`; `Back=True,False` |
| `Action/Button` | `Kind=Primary,Secondary,Text`; `State=Default,Pressed,Disabled,Loading`; `Icon=None,Leading` |
| `Action/IconButton` | `Theme=Light,Camera`; `State=Default,Pressed,Disabled` |
| `Status/Badge` | `State=Loading,Ready,Unavailable` |
| `Media/PhotoViewport` | `Mode=Hero,Analysis`; `Overlay=True,False` |
| `Detection/Box` | `Class=Leopard,Jaguar,Cheetah`; `Selected=True,False` |
| `Detection/ObjectRow` | `Class=Leopard,Jaguar,Cheetah`; `Selected=True,False` |
| `Detection/ClassCount` | `Class=Leopard,Jaguar,Cheetah`; count sebagai text property |
| `Detection/ConfidenceControl` | `State=Default,Disabled` |
| `Camera/Shutter` | `State=Default,Pressed,Disabled` |
| `Feedback/Message` | `Kind=Info,Warning,Error`; `Action=True,False` |
| `Feedback/Snackbar` | `Kind=Success,Error`; `Action=True,False` |

`PhotoViewport/Hero` memakai cover; `PhotoViewport/Analysis` memakai contain. `Detection/ClassCount` bernilai nol disembunyikan. Isi nomor, confidence, label, dan pesan memakai text properties.

### Interaksi dan aksesibilitas

- Transisi halaman 200 ms; respons tekan 100 ms; snackbar berhasil sekitar 3 detik.
- Hormati pengurangan animasi. Tidak ada scan line dekoratif yang tampak seperti pengukuran nyata.
- Targetkan rasio kontras teks normal minimum 4.5:1; periksa kembali setelah opacity atau foto ditambahkan.
- Uji skala teks 100%, 130%, 200%; kontrol serta daftar boleh bertambah tinggi.
- Beri semantic label pada ikon, slider, status, dan objek. Contoh `Objek 1, Leopard, confidence 92 persen`.
- Pembaca layar mengakses daftar objek; jangan membacakan overlay dekoratif dua kali.
- Pembaruan kamera langsung tidak diumumkan setiap frame.

## 9. Aturan copy

| Gunakan | Hindari |
| --- | --- |
| `Buka kamera` | `Mulai petualangan` |
| `Pilih foto` | `Upload image`, bila tidak ada unggahan server |
| `Deteksi foto` | `Submit` |
| `Batas confidence` | `Tingkat akurasi` pada slider |
| `Belum ada hewan terdeteksi` | `Tidak ada hewan` |
| `Simpan hasil` | `Download` untuk penyimpanan lokal |
| Pesan spesifik + `Coba lagi` | `Oops!`, `Error unknown` |

Persen ditulis `92%`, tanpa desimal. Gunakan `1 objek terdeteksi` atau `2 objek terdeteksi`. Hindari klaim `100% akurat`, `pasti benar`, atau `real-time tanpa lag`.

## 10. Aset dan hasil ekspor

### Foto untuk desain

- Gunakan materi proyek dalam `dataset/` sebagai kandidat mockup, catat file sumber pada anotasi Figma.
- Siapkan contoh satu objek, beberapa objek, dan tanpa hasil. Isi foto harus masuk akal terhadap kotak serta nama kelas contoh.
- Beranda boleh crop 4:3; pratinjau dan hasil selalu mempertahankan foto utuh dengan orientasi yang sama.
- Overlay kotak berupa layer terpisah dari foto.
- Bundel hanya foto contoh yang diperlukan; seluruh dataset training tidak masuk aplikasi.

### Simpan hasil

Ekspor foto pada resolusi sumber dengan kotak, nomor objek, kelas, dan confidence. Ukuran garis serta label menyesuaikan resolusi ekspor. Panel aplikasi, tombol, slider, dan status bar tidak ikut disimpan.

Tambahkan footer di luar foto: `Totol — hasil prediksi model`. Tinggi kanvas bertambah untuk footer, sehingga foto tidak dipotong atau ditimpa. Penyimpanan tidak membuat riwayat internal permanen.

## 11. Struktur file Figma

| Page | Isi |
| --- | --- |
| `00 — Brief` | Tujuan, scope, alur, keputusan yang belum diuji |
| `01 — Foundations` | Variables warna, text styles, spacing, grid, ikon |
| `02 — Components` | Master components, variants, aturan penggunaan |
| `03 — Screens` | Layar ukuran 360 dan state |
| `04 — Prototype` | Instance layar yang dihubungkan untuk demo |
| `05 — Handoff` | Frame 320 dan 412, text scaling, aset, catatan Flutter |

Nama frame:

```text
Home/Ready/360
Home/LoadingModel/360
Home/ModelUnavailable/360
Home/ModelError/360
Camera/Permission/360
Camera/Ready/360
Camera/LiveDetection/360
Camera/PermissionDenied/360
Camera/PermissionPermanent/360
Camera/Unavailable/360
Preview/Ready/360
Preview/UnreadablePhoto/360
Processing/Photo/360
Processing/Failed/360
Result/Single/360
Result/Multiple/360
Result/Empty/360
Result/Updating/360
Result/UpdateFailed/360
Result/Saved/360
Result/SaveFailed/360
About/Default/360
```

Gunakan Auto Layout vertikal untuk layar, Fill container untuk panel/tombol, Hug contents untuk teks. Absolute positioning hanya untuk overlay dan kontrol yang memang mengambang.

Nama Variables mengikuti token dokumen ini. Setiap layar diberi anotasi: tujuan, tindakan masuk/keluar, area scroll, elemen tetap, safe area, serta state terkait. `Camera/LiveDetection` diberi label **Tahap lanjutan — perlu validasi perangkat**.

Semua mockup prediksi mencantumkan anotasi **Data contoh desain** di luar frame aplikasi. Jangan memasukkan anotasi handoff ke tampilan pengguna.

## 12. Pemetaan ke Flutter

Bagian ini hanya untuk handoff pengembang. Istilah implementasi tidak dimasukkan ke UI.

| Desain | Lokasi implementasi yang disarankan |
| --- | --- |
| Palet | `mobile/lib/app/theme/app_colors.dart` |
| Tipografi | `mobile/lib/app/theme/app_typography.dart` |
| Theme umum | `mobile/lib/app/theme/app_theme.dart` |
| Navigasi | `mobile/lib/app/router/app_router.dart` |
| Layar dan controller | `mobile/lib/features/<fitur>/presentation/` |
| Komponen berulang lintas fitur | `mobile/lib/shared/widgets/` |
| Kotak dan pemetaan koordinat | `mobile/lib/features/detection/presentation/widgets/` |
| Pemuatan model dan inferensi | `mobile/lib/features/detection/data/services/` |
| Repository deteksi | `mobile/lib/features/detection/data/repositories/` |
| Data hasil dan aturan kelas | `mobile/lib/features/detection/domain/` |
| Model Android | `mobile/assets/models/` |
| Font lokal | `mobile/assets/fonts/` |
| Foto contoh | `mobile/assets/images/` |

Fondasi awal telah disiapkan pada 2 Januari 2027: tema, shell navigasi, dependency, font, serta kontrak kelas/confidence. Tabel ini mencantumkan lokasi saat fitur diimplementasikan; kamera, inferensi, dan penyimpanan belum aktif. Struktur lengkap serta requirements berada di `mobile/docs/architecture.md` dan `mobile/docs/requirements.md`.

Pisahkan status `loadingModel`, `ready`, `processing`, `updating`, `success`, `empty`, dan `error` agar sesuai dengan state Figma. Pemuatan model dan inferensi tidak dijalankan dalam build widget.

## 13. Urutan pengerjaan dan checklist

1. Foundations, komponen, beranda, pratinjau, hasil satu objek.
2. Hasil beberapa objek, kosong, pemuatan, dan error.
3. Kamera foto serta izin.
4. Simpan hasil dan tentang.
5. Kamera langsung setelah validasi model dan perangkat.

Desain siap diimplementasikan ketika:

- [ ] Nama produk, font, warna, dan komponen sama pada seluruh layar.
- [ ] Alur galeri sampai hasil dan kembali dapat didemokan.
- [ ] Kamera, izin ditolak, dan kamera tidak tersedia memiliki jalan keluar.
- [ ] Model belum tersedia dibedakan dari hasil kosong.
- [ ] Satu objek, beberapa objek, dan hasil kosong memiliki mockup.
- [ ] Nomor, kelas, warna, dan confidence konsisten pada foto serta daftar.
- [ ] Seluruh angka mockup ditandai sebagai data contoh desain.
- [ ] Letterbox dan orientasi tidak menggeser kotak.
- [ ] Tombol dapat dijangkau pada frame 320, 360, dan 412.
- [ ] Skala teks 200% tidak memotong informasi atau tindakan.
- [ ] Pesan gagal menjelaskan tindakan pemulihan.
- [ ] Aset, variants, token, dan perilaku tersedia untuk pengembang.
- [ ] Fitur tahap lanjutan ditandai jelas pada handoff.

Perubahan nama produk, warna, font, kelas, threshold awal, navigasi, copy tombol, atau perilaku simpan wajib diperbarui pada Markdown, Figma, dan Flutter bersama.

| Tanggal | Versi | Perubahan |
| --- | --- | --- |
| 2 Januari 2027 | 1.0 | Rancangan awal aplikasi Flutter Android dan acuan Figma |
