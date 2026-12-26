# Mengkritisi paper yang sudah terbit

## Langkah

1. **Rekam jejak.** `python3 scripts/periksa_terbitan.py <DOI>`. Bila `JARINGAN DITUTUP`, buka halaman jurnalnya lewat pencarian web.
2. **Naskah lengkap.** Pakai berkas pengguna atau versi bebas akses. Kritik metode tidak boleh hanya bertumpu pada abstrak; bila hanya abstrak yang ada, katakan dan berhenti di tahap itu. Baca juga lampiran, registrasi, serta data atau kode bila tersedia.
3. **Angka.** Simpan teksnya sebagai `paper.txt`, lalu `python3 scripts/ekstrak_angka.py paper.txt --keluar angka.csv`. Skrip hanya membaca statistik di teks, jadi tambahkan isi tabel ke `angka.csv` sendiri dan jalankan `periksa_angka.py`.
4. **Gambar dan pustaka** seperti pada naskah biasa.
5. **Peta klaim.** Tulis 3 sampai 7 klaim utama. Untuk setiap klaim: kutipan, bukti yang dipakai, letaknya, dan apakah bukti itu cukup.
6. **Rancangan dan pelaporan** dengan tabel di bawah.
7. **Tulis kritiknya**, termasuk kekuatan paper.

## Panduan pelaporan menurut rancangan

| Rancangan | Panduan | Pertanyaan terpenting |
| --- | --- | --- |
| Uji acak | CONSORT | Pengacakan dan penyamarannya jelas? Luaran utama sama dengan registrasi? |
| Observasional | STROBE | Perancu apa yang belum dikendalikan? |
| Uji diagnostik | STARD | Baku emasnya apa, dan pembacanya disamarkan? |
| Model prediksi, machine learning | TRIPOD+AI | Data uji benar-benar terpisah? Ada validasi luar? |
| Tinjauan sistematis | PRISMA 2020 | Pencariannya bisa diulang? Risiko biasnya dinilai? |
| Hewan | ARRIVE | Satuan percobaannya hewan atau sel? |
| Kualitatif | COREQ atau SRQR | Bagaimana tema diturunkan dari data? |

Panduan pelaporan menilai kelengkapan tulisan, bukan mutu penelitian. Butir yang tidak dilaporkan belum tentu tidak dilakukan.

## Ancaman terhadap kesimpulan

- **Rancangan:** klaim sebab-akibat dari data potong lintang, tanpa kelompok pembanding, sampel yang tidak mewakili populasi klaim.
- **Statistik:** banyak uji tanpa koreksi, subkelompok yang dipilih setelah melihat hasil, "tidak signifikan" dibaca sebagai "tidak ada pengaruh", perbedaan signifikansi dibaca sebagai signifikansi perbedaan, data bersarang dianggap bebas, besar pengaruh dan intervalnya tidak dilaporkan.
- **Pengukuran:** instrumen tanpa bukti validitas untuk populasi itu, luaran pengganti.
- **Machine learning:** kebocoran data. [Telaah di 17 bidang](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856) menemukan kebocoran yang memengaruhi 294 paper. Periksa: tidak ada data uji terpisah; praproses, pemilihan fitur, atau oversampling sebelum data dibagi; duplikat lintas pembagian; fitur yang memuat jawaban; data masa depan dipakai memprediksi masa lalu; orang yang sama di data latih dan uji; data uji berbeda dari populasi klaim. Periksa juga pembanding yang lemah, satu kali pelatihan tanpa sebaran hasil, dan akurasi pada kelas yang timpang.
- **Penulisan:** abstrak lebih kuat daripada hasil, keterbatasan yang mengubah kesimpulan hanya disebut sekilas, sitasi yang tidak mendukung kalimatnya.

## Menulis kritik

Untuk setiap kritik tulis: klaim yang dikutip dan letaknya, masalahnya, akibatnya bagi kesimpulan, penjelasan lain yang wajar, dan analisis atau data yang bisa menjawabnya. Bedakan tiga hal: kesalahan yang bisa dihitung ulang, kelemahan metode, dan perbedaan pendapat ilmiah.

Kritik karya, bukan orangnya. Jangan menebak niat, jangan menilai dari negara, kampus, atau nama jurnal.

## Tindak lanjut

- Bila pengguna penulisnya sendiri, bantu menyiapkan koreksi ke jurnal.
- Bila pengguna pembaca, urutannya: periksa ulang, tanyakan ke penulis korespondensi bila aman, lalu tulis ke editor. COPE menyarankan kekhawatiran disampaikan langsung ke jurnal atau penerbit dengan bahasa netral dan berdasar fakta, dan identitas pelapor dilindungi.
- Bila diminta, buat draf surat ke editor: identitas paper, pengamatan yang bisa diulang, pertanyaan yang diajukan, dan lampiran hitungan. Tanpa tuduhan. Pengguna yang mengirimnya.
- Ingatkan bahwa memublikasikan temuan di media sosial sebelum penulis sempat menjawab bisa merugikan orang yang tidak bersalah dan berisiko hukum.
