# Memeriksa gambar

1. Jalankan `python3 scripts/periksa_gambar.py naskah.docx --bantu bantu --csv hasil-gambar.csv`. Bisa juga PDF, PPTX, folder, atau berkas gambar. Pakai berkas asli; gambar dalam PDF sudah kehilangan metadatanya.
2. Buka dengan mata setiap gambar yang ditandai, lalu gambar lain yang memuat data (foto, blot, mikroskop, citra medis, grafik), beserta versi kontras tingginya di folder `bantu`.
3. Baca keterangan gambar sebelum menulis temuan. Gambar yang sama sering dipakai ulang secara sah.
4. Bila temuan penting, minta berkas mentah dari alat (misalnya DICOM, CZI, TIFF asli) dan bandingkan. Hanya berkas mentah yang bisa menyelesaikan pertanyaan.

| Temuan | Arti | Penjelasan yang wajar |
| --- | --- | --- |
| JEJAK AI | Metadata menyebut model AI atau menyimpan prompt | Ilustrasi yang memang dibuat dengan AI. Cek aturan jurnal dan pernyataan pemakaian AI |
| INFO ASAL | Ada kredensial konten C2PA | Kamera dan aplikasi biasa juga menuliskannya |
| INFO SUNTING | Pernah disimpan dengan penyunting gambar | Lazim saat menyusun panel. Jangan dilaporkan sebagai masalah |
| GAMBAR GANDA | Dua gambar hampir identik, juga bila diputar atau dicerminkan | Versi cetak dan daring, kontrol yang dipakai bersama |
| AREA SAMA | Satu area muncul di dua tempat | Ikon, teks tabel, panel yang memang memakai foto yang sama |

## Yang dicari dengan mata

- **Foto, blot, mikroskop:** batas lurus mendadak pada latar, latar yang terlalu bersih di sekitar satu pita, pita atau sel yang bentuknya sama persis, derau yang berbeda antar bagian, tepi yang kabur hanya di satu tempat. Sambungan pada blot boleh ada bila diberi garis dan dijelaskan.
- **Ciri gambar buatan AI:** huruf atau angka yang tidak terbaca, label yang tidak bermakna, anatomi atau alat yang mustahil, skala tanpa satuan, struktur berulang yang terlalu rapi, pencahayaan yang bertentangan.
- **Grafik:** titik data tidak cocok dengan tabel, batang galat sama persis di semua kelompok, sumbu terpotong, skala ganda, jumlah titik berbeda dari n.
- **Citra medis dan dataset gambar:** gambar yang sama ada di data latih dan data uji, penanda atau label yang membocorkan jawaban.

## Batas

- Tanpa jejak AI bukan berarti asli. Metadata hilang saat gambar disimpan ulang, ditangkap layar, atau masuk PDF. Metadata juga bisa ditulis siapa saja.
- Jangan memberi persentase kemungkinan AI, dan jangan menyimpulkan "dibuat AI" dari ciri mata saja. Tulis "perlu berkas mentah". Pada [uji tiga pendeteksi AI untuk western blot](https://peerj.com/articles/18988), 6 sampai 28 dari 48 gambar asli salah dituduh.
- Pencarian area salinan tidak lengkap. Pada percobaan dengan gambar artikel terbit, sekitar separuh salinan berukuran 96 x 96 piksel yang sengaja ditanam tidak tertangkap. Salinan yang diputar, diperbesar, atau diubah kontrasnya secara tidak merata lebih sulit lagi. Tidak ada temuan bukan berarti bersih.
