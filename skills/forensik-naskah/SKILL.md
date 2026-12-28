---
name: forensik-naskah
description: Memeriksa integritas naskah atau paper yang sudah terbit secara super ketat, yaitu angka yang mustahil, nilai p yang tidak sesuai, pola janggal pada data mentah, gambar ganda atau berjejak AI, sitasi dan daftar pustaka yang bermasalah, status penarikan, sinyal paper mill, dan pernyataan etik, lalu mengkritisi metode dan klaimnya. Pakai saat pengguna meminta forensik naskah, kritik atau telaah paper, cek data fabrikasi, cek statistik, cek gambar, cek sitasi, cek daftar pustaka, cek etika penelitian, deteksi paper mill, atau telaah sebelum kirim ke jurnal.
---

# Forensik Naskah

Tujuan: menunjukkan hal yang perlu dijelaskan penulis, lengkap dengan letak dan hitungannya. Alat ini tidak menetapkan pelanggaran.

## Mode super ketat

Ini mode bawaan. Ketat berarti teliti memeriksa, bukan ringan menuduh.

1. **Periksa semuanya.** Forensik naskah mencakup angka dan data, gambar, sitasi dan daftar pustaka, lalu etik. Untuk paper yang sudah terbit atau naskah orang lain, tambahkan sinyal paper mill. Untuk paper terbit, tambahkan juga rekam jejak dan kritik. Bila pengguna meminta satu hal, misalnya cek sitasi, kerjakan bagian itu saja.
2. **Jaga berkas asli.** Jangan mengubahnya. Catat nama berkas dan sidiknya dengan `sha256sum`.
3. **Buat catatan cakupan.** Hitung seluruh tabel, gambar, hasil uji statistik, dan referensi. Setiap butir berakhir dengan status DIUJI atau TIDAK DIUJI beserta alasannya. Jangan memeriksa contoh saja tanpa mengatakannya.
4. **Dua putaran.** Putaran pertama mencari temuan. Putaran kedua mencoba menggugurkannya: buka lagi naskah di letak itu, cocokkan salinan angka, baca catatan kaki dan keterangan gambar, lalu cari penjelasan yang sah. Hanya temuan yang bertahan yang dilaporkan, dan sebutkan jumlah yang gugur.
5. **Beri tingkat.** BERAT: mengubah kesimpulan utama. SEDANG: mengubah angka atau klaim pendukung. RINGAN: tidak mengubah kesimpulan. Tingkat menilai dampak, bukan niat.
6. **Jawab pertanyaan kerangka.** Baca [kerangka.md](referensi/kerangka.md) dan isi pertanyaannya. Acuannya INSPECT-SR, REAPPRAISED, ISO 21043, ENFSI, dan COPE.

Baca juga [gambar.md](referensi/gambar.md) sebelum memeriksa gambar dan [kritik-paper.md](referensi/kritik-paper.md) bila papernya sudah terbit atau pengguna meminta kritik, serta [papermill.md](referensi/papermill.md) sebelum menilai sinyal paper mill. Perintah `scripts/...` di berkas-berkas itu berada di `${CLAUDE_SKILL_DIR}`.

## Angka dan data

1. Tanyakan peran pengguna bila belum jelas: penulis yang memeriksa naskahnya sendiri, pembimbing, atau penelaah. Bila naskah milik orang lain dan masih dalam telaah tertutup, ingatkan untuk mengecek aturan jurnal tentang mengunggah naskah ke layanan AI.
2. Baca seluruh naskah. Salin angka yang bisa diuji ke `angka.csv` persis seperti tertulis, termasuk jumlah desimalnya. Kolom: `jenis,lokasi,nilai,n,df1,df2,p,butir,catatan`. Contoh ada di `${CLAUDE_SKILL_DIR}/contoh/angka-contoh.csv`.
   - `rerata` hanya untuk data bilangan bulat, misalnya skor Likert, umur dalam tahun, atau jumlah. Untuk skala gabungan yang dirata-ratakan, isi `butir` dengan jumlah butirnya.
   - `n` adalah jumlah orang yang benar-benar menjawab bagian itu, bukan selalu total sampel. Bila tidak jelas, jangan diuji dan catat.
   - Jangan masukkan rerata berat, waktu, atau ukuran lain yang nilainya bisa pecahan.
   - Statistik di teks bisa dibaca otomatis: `python3 ${CLAUDE_SKILL_DIR}/scripts/ekstrak_angka.py naskah.txt --keluar angka.csv`. Isi tabel tetap disalin sendiri.
   - Jenis lain yang bisa diuji dan kolomnya:
     - `sd` (rerata, n, min, maks): simpangan baku data bilangan bulat, satu butir
     - `t2` (m1, sd1, n1, m2, sd2, n2): nilai t dua kelompok bebas dari rerata dan SD
     - `rasio` atau `selisih` (bawah, atas, p): OR, RR, HR, atau selisih dengan interval kepercayaan 95%
     - `f1` (presisi, recall) dan `akurasi` (sensitivitas, spesifisitas, npos, nneg): hasil klasifikasi; bukan rata-rata makro
3. Jalankan `python3 ${CLAUDE_SKILL_DIR}/scripts/periksa_angka.py angka.csv --csv hasil-angka.csv`.
4. Bila ada data mentah berbentuk CSV, jalankan dengan `--data mentah.csv`. Skrip mencari blok nilai yang berulang, angka akhir yang tidak merata, dan responden yang menjawab sama terus. Minta pengguna menghapus nama, NIM, dan pengenal lain lebih dulu.
5. Untuk setiap TIDAK KONSISTEN, baca ulang naskah dan pastikan angka, n, dan derajat bebasnya disalin dengan benar. Perbaiki salinan yang salah, lalu jalankan ulang. Uji satu arah, varians tak sama (Welch), dan interval bootstrap atau eksak bisa menghasilkan temuan yang wajar.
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

## Daftar periksa etik

Jangan mengubah naskah sebelum diminta. Untuk setiap butir tulis ADA (dengan kutipan dan letaknya), TIDAK TERLIHAT, atau TIDAK BERLAKU:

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
- Jangan menyatakan sebuah teks ditulis AI atau sebuah gambar buatan AI tanpa jejak di metadatanya, dan jangan memberi persentase. Alat ini bukan pemeriksa plagiarisme.
- Jangan menyatakan sebuah paper berasal dari paper mill. Sebutkan sinyal yang ditemukan dan seberapa kuat menurut papermill.md.
- Paper yang sudah ditarik boleh disebut ditarik, dengan tanggal dan alasan menurut pemberitahuan resminya saja.
- Penetapan pelanggaran di perguruan tinggi adalah wewenang pimpinan dan senat menurut Permendikbudristek 39/2021. Bila pengguna adalah editor atau pembimbing, sarankan meminta penjelasan dan data mentah dari penulis lebih dulu.

## Bentuk laporan

1. **Ringkasan**, dua atau tiga kalimat: jumlah temuan per tingkat, dan apakah kesimpulan utama masih berdiri.
2. **Temuan**, dari BERAT ke RINGAN: letak, yang tertulis, hasil pemeriksaan, penjelasan yang wajar, yang perlu disiapkan penulis.
3. **Sitasi dan daftar pustaka:** hanya yang bermasalah. Dahulukan DITARIK, lalu TIDAK ADA DI DAFTAR.
4. **Etik:** hanya butir TIDAK TERLIHAT.
5. **Kritik**, untuk paper terbit atau bila diminta: kekuatan, peta klaim, lalu kelemahan.
6. **Yang lolos:** pemeriksaan yang hasilnya menguatkan naskah.
7. **Cakupan:** jumlah yang diuji dari seluruhnya per jenis, yang tidak diuji dan alasannya, jumlah temuan yang gugur di putaran kedua, dan sidik berkas. Plagiarisme dan keaslian data tidak pernah diperiksa.
