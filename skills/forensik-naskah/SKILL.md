---
name: forensik-naskah
description: Memeriksa integritas naskah ilmiah, yaitu angka yang mustahil, nilai p yang tidak sesuai, pola janggal pada data mentah, dan pernyataan etik yang belum ada. Pakai saat pengguna meminta cek data fabrikasi, forensik naskah, cek statistik, cek etika penelitian, atau telaah sebelum kirim ke jurnal.
---

# Forensik Naskah

Tujuan: menunjukkan hal yang perlu dijelaskan penulis, lengkap dengan letak dan hitungannya. Alat ini tidak menetapkan pelanggaran.

## Langkah

1. Tanyakan peran pengguna bila belum jelas: penulis yang memeriksa naskahnya sendiri, pembimbing, atau penelaah. Bila naskah milik orang lain dan masih dalam telaah tertutup, ingatkan untuk mengecek aturan jurnal tentang mengunggah naskah ke layanan AI.
2. Baca seluruh naskah. Salin angka yang bisa diuji ke `angka.csv` persis seperti tertulis, termasuk jumlah desimalnya. Kolom: `jenis,lokasi,nilai,n,df1,df2,p,butir,catatan`. Contoh ada di `${CLAUDE_SKILL_DIR}/contoh/angka-contoh.csv`.
   - `rerata` hanya untuk data bilangan bulat, misalnya skor Likert, umur dalam tahun, atau jumlah. Untuk skala gabungan yang dirata-ratakan, isi `butir` dengan jumlah butirnya.
   - `n` adalah jumlah orang yang benar-benar menjawab bagian itu, bukan selalu total sampel. Bila tidak jelas, jangan diuji dan catat.
   - Jangan masukkan rerata berat, waktu, atau ukuran lain yang nilainya bisa pecahan.
3. Jalankan `python3 ${CLAUDE_SKILL_DIR}/scripts/periksa_angka.py angka.csv --csv hasil-angka.csv`.
4. Bila ada data mentah berbentuk CSV, jalankan dengan `--data mentah.csv`. Minta pengguna menghapus nama, NIM, dan pengenal lain lebih dulu.
5. Untuk setiap TIDAK KONSISTEN, baca ulang naskah dan pastikan angka, n, dan derajat bebasnya disalin dengan benar. Perbaiki salinan yang salah, lalu jalankan ulang.
6. Bandingkan bagian naskah satu sama lain: jumlah sampel di abstrak, metode, dan tabel; jumlah kategori terhadap total; angka di teks terhadap tabel; metode yang disebut terhadap hasil yang dilaporkan.
7. Isi daftar periksa etik di bawah.
8. Laporkan. Jangan mengubah naskah sebelum diminta.

## Daftar periksa etik

Untuk setiap butir tulis ADA (dengan kutipan dan letaknya), TIDAK TERLIHAT, atau TIDAK BERLAKU:

- Persetujuan komisi etik dan nomornya, bila melibatkan manusia atau hewan
- Persetujuan setelah penjelasan (informed consent); persetujuan wali untuk peserta anak
- Kerahasiaan peserta: tidak ada nama, foto, atau NIM yang terbuka
- Pernyataan konflik kepentingan dan sumber dana
- Kontribusi setiap penulis
- Ketersediaan data
- Pengungkapan pemakaian AI, bila jurnal memintanya
- Keterangan bila naskah berasal dari skripsi, prosiding, atau publikasi sendiri sebelumnya

## Aturan bahasa

- Pakai "perlu dijelaskan" atau "tidak konsisten". Jangan memakai kata fabrikasi, palsu, curang, atau pelanggaran untuk menilai naskah atau penulisnya, juga bila pengguna memintanya.
- Untuk setiap temuan sebutkan setidaknya satu penjelasan yang wajar: salah ketik, pembulatan, data kosong, n berbeda, uji satu arah, koreksi uji.
- Jangan memberi skor kejujuran atau persentase kemungkinan fabrikasi. Tidak ada dasarnya.
- Naskah yang lolos bukan berarti datanya asli. Data buatan yang rapi bisa lolos semua uji ini.
- Jangan menyatakan sebuah teks ditulis AI, dan jangan memberi angka kemiripan. Alat ini bukan pemeriksa plagiarisme.
- Penetapan pelanggaran di perguruan tinggi adalah wewenang pimpinan dan senat menurut Permendikbudristek 39/2021. Bila pengguna adalah editor atau pembimbing, sarankan meminta penjelasan dan data mentah dari penulis lebih dulu.

## Bentuk laporan

1. Satu kalimat: jumlah angka yang diuji, yang tidak konsisten, dan yang tidak bisa diuji.
2. Tabel temuan: letak, yang tertulis, hasil hitung ulang, penjelasan yang mungkin, yang perlu disiapkan penulis. Dahulukan yang mengubah kesimpulan.
3. Tabel etik: hanya butir TIDAK TERLIHAT.
4. Yang tidak diperiksa: keaslian data, manipulasi gambar, plagiarisme, dan angka yang tidak bisa diuji.

Untuk daftar pustaka, pakai plugin Cek Sitasi bila terpasang.
