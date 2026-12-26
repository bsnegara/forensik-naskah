---
name: forensik-naskah
description: Memeriksa integritas naskah ilmiah, yaitu angka yang mustahil, nilai p yang tidak sesuai, pola janggal pada data mentah, sitasi yang tidak cocok dengan daftar pustaka, referensi yang tidak ditemukan atau sudah ditarik, dan pernyataan etik yang belum ada. Pakai saat pengguna meminta forensik naskah, cek data fabrikasi, cek statistik, cek sitasi, cek daftar pustaka, cek etika penelitian, atau telaah sebelum kirim ke jurnal.
---

# Forensik Naskah

Tujuan: menunjukkan hal yang perlu dijelaskan penulis, lengkap dengan letak dan hitungannya. Alat ini tidak menetapkan pelanggaran.

## Memilih pemeriksaan

Bila pengguna meminta satu hal, misalnya cek sitasi, kerjakan bagian itu saja. Bila meminta forensik naskah, kerjakan semuanya: angka dan data, sitasi dan daftar pustaka, lalu etik.

## Angka dan data

1. Tanyakan peran pengguna bila belum jelas: penulis yang memeriksa naskahnya sendiri, pembimbing, atau penelaah. Bila naskah milik orang lain dan masih dalam telaah tertutup, ingatkan untuk mengecek aturan jurnal tentang mengunggah naskah ke layanan AI.
2. Baca seluruh naskah. Salin angka yang bisa diuji ke `angka.csv` persis seperti tertulis, termasuk jumlah desimalnya. Kolom: `jenis,lokasi,nilai,n,df1,df2,p,butir,catatan`. Contoh ada di `${CLAUDE_SKILL_DIR}/contoh/angka-contoh.csv`.
   - `rerata` hanya untuk data bilangan bulat, misalnya skor Likert, umur dalam tahun, atau jumlah. Untuk skala gabungan yang dirata-ratakan, isi `butir` dengan jumlah butirnya.
   - `n` adalah jumlah orang yang benar-benar menjawab bagian itu, bukan selalu total sampel. Bila tidak jelas, jangan diuji dan catat.
   - Jangan masukkan rerata berat, waktu, atau ukuran lain yang nilainya bisa pecahan.
3. Jalankan `python3 ${CLAUDE_SKILL_DIR}/scripts/periksa_angka.py angka.csv --csv hasil-angka.csv`.
4. Bila ada data mentah berbentuk CSV, jalankan dengan `--data mentah.csv`. Minta pengguna menghapus nama, NIM, dan pengenal lain lebih dulu.
5. Untuk setiap TIDAK KONSISTEN, baca ulang naskah dan pastikan angka, n, dan derajat bebasnya disalin dengan benar. Perbaiki salinan yang salah, lalu jalankan ulang.
6. Bandingkan bagian naskah satu sama lain: jumlah sampel di abstrak, metode, dan tabel; jumlah kategori terhadap total; angka di teks terhadap tabel; metode yang disebut terhadap hasil yang dilaporkan.

## Sitasi dan daftar pustaka

1. Simpan isi naskah tanpa daftar pustaka sebagai `naskah.txt`, termasuk isi tabel dan keterangan gambar. Simpan daftar pustaka sebagai `daftar.txt`, satu referensi per baris. Salin apa adanya. Hitung jumlah referensi dan cocokkan dengan naskah.
2. Cocokkan sitasi dengan daftar: `python3 ${CLAUDE_SKILL_DIR}/scripts/periksa_sitasi.py naskah.txt daftar.txt --csv hasil-sitasi.csv --penulis "nama belakang penulis; ..."`. Skrip ini tidak memerlukan internet.
   - Gaya yang dikenali: nama-tahun dan nomor dalam kurung siku. Bila naskah memakai nomor kecil di atas atau nomor dalam kurung biasa, tulis ulang sebagai `[1]` di `naskah.txt` saja.
3. Baca ulang tempat setiap temuan di naskah sebelum melaporkannya. Buang yang bukan sitasi, misalnya nomor hibah.
4. Periksa keberadaan referensi: `python3 ${CLAUDE_SKILL_DIR}/scripts/periksa_pustaka.py daftar.txt --csv hasil-pustaka.csv`. Skrip ini memakai internet. Berkas `.bib` bisa dipakai langsung.
   - Bila keluarannya `JARINGAN DITUTUP`, jelaskan dengan bahasa sederhana: di claude.ai buka Settings > Capabilities, nyalakan "Use the internet while making files", klik "Allowed websites", lalu tambahkan `api.openalex.org` dan `api.crossref.org` bila ada pilihan menambah situs. Di akun kampus, pengelola akun yang mengaturnya. Pilihan lain, periksa lewat pencarian web mulai dari 10 referensi yang dipilih pengguna; yang belum dibuka tetap BELUM DICEK.
5. Untuk TIDAK COCOK dan TIDAK DITEMUKAN, cari lagi lewat pencarian web bila tersedia. Catat tautan yang benar-benar dibuka.
6. Bila pengguna meminta, periksa apakah sumber mendukung kalimat yang mengutipnya. Lakukan hanya untuk sumber yang abstrak atau isinya bisa dibuka, kutip bagian yang relevan, dan sebutkan bila yang dibaca hanya abstrak. Bila tidak bisa dibuka, tulis BELUM DIPERIKSA.

| Temuan | Arti | Penjelasan yang wajar |
| --- | --- | --- |
| TIDAK ADA DI DAFTAR | Disitasi di teks, tidak ada di daftar pustaka | Lupa ditambahkan, atau salah eja nama |
| TAHUN BERBEDA | Penulis ada, tahunnya lain | Salah ketik, atau referensi lain belum dicantumkan |
| TIDAK DISITASI | Ada di daftar, tidak disitasi di teks | Sisa revisi, atau hanya disitasi di tabel |
| AMBIGU | Dua referensi berpenulis dan bertahun sama | Belum diberi huruf a dan b |
| SITASI SEKUNDER | Dikutip lewat sumber lain | Sumber asli sulit diperoleh |
| KEMBAR DI DAFTAR | Dua entri tampak sama, atau memakai DOI yang sama | Impor ganda, atau DOI salah tempel |
| COCOK | Judul, tahun, dan penulis pertama sesuai basis data | Isi sumber tetap perlu dibaca |
| TIDAK COCOK | Rekamannya berbeda | Edisi lain, tahun daring, atau DOI salah |
| DITARIK | Artikel sudah ditarik | Penarikan terjadi setelah naskah ditulis |
| TIDAK DITEMUKAN | Tidak ada di OpenAlex dan Crossref | Buku dan jurnal nasional sering belum terindeks |
| BELUM DICEK | Layanan gagal dihubungi | Ulangi nanti |

- TIDAK DITEMUKAN bukan bukti referensi palsu. Jangan mengarang DOI atau referensi pengganti, dan jangan memberi status dari ingatan.
- Calon DOI dari skrip harus dibuka dulu karena karya lain bisa berjudul sama.
- Bila hanya tahunnya berbeda dari basis data, tulis sebagai hal yang perlu dicek.
- Profil daftar pustaka (porsi 5 tahun terakhir, porsi sitasi diri) hanya angka. Tidak ada batas umum, jadi bandingkan dengan aturan jurnal yang dituju dan jangan menyimpulkan niat penulis.

## Laporan

Isi daftar periksa etik di bawah, lalu laporkan. Jangan mengubah naskah sebelum diminta.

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

1. Satu atau dua kalimat: jumlah angka yang diuji dan yang tidak konsisten, serta jumlah sitasi dan referensi yang bermasalah per status.
2. Tabel temuan: letak, yang tertulis, hasil hitung ulang, penjelasan yang mungkin, yang perlu disiapkan penulis. Dahulukan yang mengubah kesimpulan.
3. Tabel sitasi dan daftar pustaka: hanya yang bermasalah. Dahulukan DITARIK, lalu TIDAK ADA DI DAFTAR.
4. Tabel etik: hanya butir TIDAK TERLIHAT.
5. Yang tidak diperiksa: keaslian data, isi sumber yang belum dibuka, manipulasi gambar, plagiarisme, dan angka yang tidak bisa diuji.
