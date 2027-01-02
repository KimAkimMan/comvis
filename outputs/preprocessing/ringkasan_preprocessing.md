# Hasil preprocessing Hakim

Berkas ini dihasilkan dari audit data aktual. Notebook Dika dan Deco serta dataset mentah dipertahankan.

Dari 709 gambar sumber, 693 dipakai dan 16 dikeluarkan dari daftar kerja.
Terdapat 696 kotak objek dan 13 koreksi kelas gambar.

| Split | Gambar | Leopard | Jaguar | Cheetah |
| --- | --- | --- | --- | --- |
| train | 485 | 159 | 164 | 162 |
| val | 104 | 34 | 36 | 35 |
| test | 104 | 35 | 35 | 36 |

Kolom spesies pada tabel menunjukkan jumlah objek. Seed 42 dan target split 70/15/15 digunakan sebelum augmentasi.

## Keputusan pembersihan

| Gambar | Keputusan | Alasan |
| --- | --- | --- |
| dataset/AFRICAN LEOPARD/008.jpg | relabel | Dikoreksi menjadi jaguar pada audit train/val: pola roset besar bertitik tengah di punggung/panggul serta leher dan moncong kekar khas jaguar. Tetap memerlukan pemeriksaan ahli. |
| dataset/AFRICAN LEOPARD/028.jpg | exclude | Hewan tampak sebagai snow leopard, di luar tiga kelas target; label tidak dipaksakan. |
| dataset/AFRICAN LEOPARD/040.jpg | relabel | Dikoreksi menjadi jaguar pada audit train/val: roset besar bertitik tengah di seluruh tubuh serta kepala lebar dan tungkai kekar khas jaguar. Tetap memerlukan pemeriksaan ahli. |
| dataset/AFRICAN LEOPARD/064.jpg | exclude | Pola dan bentuk tubuh tampak sebagai clouded leopard, di luar kelas target. |
| dataset/AFRICAN LEOPARD/069.jpg | relabel | Dikoreksi menjadi jaguar pada audit train/val: profil rahang/moncong lebar dengan roset tebal bertitik di pipi dan leher khas jaguar. Tetap memerlukan pemeriksaan ahli. |
| dataset/AFRICAN LEOPARD/092.jpg | exclude | Hewan tampak sebagai clouded leopard, di luar tiga kelas target. |
| dataset/AFRICAN LEOPARD/093.jpg | exclude | Gambar berupa ilustrasi/lukisan; dikeluarkan dari dataset foto hewan. |
| dataset/AFRICAN LEOPARD/106.jpg | relabel | Dikoreksi menjadi jaguar pada audit train/val: roset besar bertitik tengah di panggul, tubuh kekar, dan kepala lebar khas jaguar. Tetap memerlukan pemeriksaan ahli. |
| dataset/AFRICAN LEOPARD/116.jpg | relabel | Dikoreksi menjadi jaguar pada audit train/val: profil rahang tebal dengan roset besar bertitik di leher khas jaguar. Tetap memerlukan pemeriksaan ahli. |
| dataset/AFRICAN LEOPARD/125.jpg | exclude | Identitas spesies meragukan pada foto ini; dikeluarkan sampai label dapat diverifikasi. |
| dataset/AFRICAN LEOPARD/131.jpg | exclude | Hewan tampak sebagai snow leopard, di luar tiga kelas target. |
| dataset/AFRICAN LEOPARD/132.jpg | relabel | Dikoreksi menjadi jaguar berdasarkan tubuh/kepala serta pola roset bertitik; berkerabat visual dengan JAGUAR/062.jpg. Tetap memerlukan pemeriksaan manusia. |
| dataset/AFRICAN LEOPARD/172.jpg | relabel | Kelas objek dikoreksi berdasarkan ciri visual pada gambar; lihat cleaning_log.csv. |
| dataset/AFRICAN LEOPARD/178.jpg | relabel | Dikoreksi menjadi jaguar berdasarkan tubuh/kepala serta pola roset bertitik; berkerabat visual dengan JAGUAR/062.jpg. Tetap memerlukan pemeriksaan manusia. |
| dataset/CHEETAH/018.jpg | exclude | Label folder cheetah bertentangan dengan pola roset; mata berwarna biru tampak hasil edit. Sumber mirip AFRICAN LEOPARD/132.jpg. |
| dataset/CHEETAH/073.jpg | exclude | Gambar berupa ilustrasi/lukisan; dikeluarkan dari dataset foto hewan. |
| dataset/CHEETAH/119.jpg | exclude | Pola roset tidak sesuai cheetah; kelas leopard/jaguar belum dapat dipastikan dari foto ini. |
| dataset/CHEETAH/231.jpg | exclude | Detail sangat buram pada resolusi sumber sehingga batas tubuh tidak cukup pasti untuk anotasi deteksi. |
| dataset/JAGUAR/028.jpg | relabel | Dikoreksi menjadi leopard pada audit train/val: moncong sempit memanjang dan roset kecil kosong tanpa titik tengah di bahu khas leopard. Tetap memerlukan pemeriksaan ahli. |
| dataset/JAGUAR/040.jpg | exclude | Lingkaran merah buatan berada pada tubuh hewan dan menjadi artefak anotasi pada foto. |
| dataset/JAGUAR/067.jpg | relabel | Dikoreksi menjadi leopard pada audit train/val: tubuh ramping memanjang di dahan, ekor panjang, serta roset kecil kosong tanpa titik tengah khas leopard. Tetap memerlukan pemeriksaan ahli. |
| dataset/JAGUAR/099.jpg | exclude | Potret sangat terpotong dengan identitas spesies meragukan; label target belum dapat dipastikan. |
| dataset/JAGUAR/125.jpg | relabel | Dikoreksi menjadi leopard pada audit train/val: wajah/moncong sempit dengan bintik padat di pipi dan roset kosong tanpa titik di bahu khas leopard. Tetap memerlukan pemeriksaan ahli. |
| dataset/JAGUAR/148.jpg | exclude | Hewan tampak sebagai snow leopard, di luar tiga kelas target. |
| dataset/JAGUAR/150.jpg | exclude | Olahan visual ekstrem pada pola/warna dan mata; identitas kelas serta realisme foto meragukan. |
| dataset/JAGUAR/151.jpg | exclude | Versi cermin olahan visual ekstrem JAGUAR/150.jpg; dikeluarkan dengan alasan yang sama. |
| dataset/JAGUAR/194.jpg | exclude | Identitas kelas meragukan; bulu abu-abu tebal dan pola tubuh tampak berbeda dari jaguar. |
| dataset/JAGUAR/236.jpg | relabel | Dikoreksi menjadi leopard pada audit train/val: tubuh ramping menuruni dahan, ekor panjang, dan roset kosong tanpa titik tengah khas leopard. Tetap memerlukan pemeriksaan ahli. |
| dataset/JAGUAR/238.jpg | relabel | Dikoreksi menjadi leopard pada audit train/val: tubuh ramping berkaki panjang, ekor panjang melengkung, dan roset kosong tanpa titik tengah khas leopard. Tetap memerlukan pemeriksaan ahli. |

Catatan untuk watermark/teks kecil yang masih dipertahankan tersedia pada cleaning_log.csv. Gambar sumber tidak dihapus atau ditimpa.

## Audit

Seluruh pasangan gambar-label diperiksa ulang. Jumlah file hilang 0, kotak invalid 0, file yatim 0, dan kebocoran grup 0.
Manifest merupakan acuan split tetap. data.yaml menyimpan path portabel dengan root proyek sebagai dasar.

## Pemakaian oleh Deco

Jalankan pemuat berikut dari root proyek. Pemuat memeriksa artefak dan membuat YAML runtime absolut pada folder temporer.

```python
from pathlib import Path
from preprocessing_hakim import load_handoff
handoff = load_handoff(Path.cwd())
# model.train(data=handoff['data'], **handoff['train_args'], ...)
# model.val(data=handoff['data'], split='test', **handoff['evaluation_args'])
```

Baris training di atas hanya petunjuk integrasi. Modeling tetap menjadi pekerjaan Deco.
Resize/letterbox, normalisasi /255, dan augmentasi beserta kotak dilakukan Ultralytics saat runtime. Augmentasi acak hanya aktif pada train.

## Batas hasil

- Anotasi visual awal oleh asisten, belum diperiksa manusia atau ahli taksonomi.
- Batas kotak dan objek tertutup/bertumpuk masih dapat memerlukan penyempurnaan.
- Label folder dipertahankan selain koreksi eksplisit. Kesalahan kelas lain dapat tersisa.
- Pengelompokan foto terkait bersifat konservatif, tanpa metadata fotografer/sumber asli.
- Resolusi sumber 224 x 224 membatasi detail. Resize 640 tidak menambah informasi.

Lulus audit struktur berarti artefak dapat dimuat. Status ini tidak menyatakan anotasi telah diverifikasi manusia atau ahli taksonomi.
