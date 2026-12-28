# Sinyal paper mill

Paper mill adalah pihak yang memproduksi dan menjual naskah atau posisi penulis. Polanya jarang terlihat pada satu paper. [COPE](https://publicationethics.org/sites/default/files/addressing-batch-article-manipulation.pdf) menyarankan menilai sekumpulan paper bersama-sama, karena petunjuknya sering baru tampak setelah beberapa artikel dibandingkan.

## Langkah

1. **Teks satu paper.** Simpan isi paper tanpa daftar pustaka, lalu `python3 scripts/periksa_papermill.py paper.txt`.
2. **Beberapa paper sekaligus**, bila pengguna editor, pengelola jurnal, atau penyusun tinjauan sistematis: `python3 scripts/periksa_papermill.py a.txt b.txt c.txt`. Pakai paper yang memang dicurigai berkaitan, misalnya dari satu edisi khusus. Buka dan bandingkan sendiri setiap pasangan yang ditandai.
3. **Rujukan.** `python3 scripts/periksa_terbitan.py <DOI>` menghitung rujukan yang sudah ditarik. Untuk naskah yang belum terbit, pakai `periksa_pustaka.py`.
4. **Gambar antar paper.** Kumpulkan gambarnya dalam satu folder dan jalankan `periksa_gambar.py folder`.
5. **Baca sendiri** butir di bawah. Skrip tidak bisa menilainya.

## Kekuatan setiap sinyal

Diuji pada 461 paper yang ditarik dengan alasan paper mill menurut data Retraction Watch, dan 457 paper lain dari jurnal dan tahun yang sama. Kebanyakan bidang biomedis, sebagian komputer dan teknik.

| Sinyal | Hasil uji | Cara membaca |
| --- | --- | --- |
| TEKS SAMA antar paper | 15 pasangan ditandai, 14 di antaranya sesama paper mill. Pada 969 artikel acak: tidak ada | Paling kuat. Hanya berguna bila paper sejenisnya ikut diperiksa |
| Dua atau lebih rujukan ditarik | 19% paper mill, 3% pembanding | Cukup kuat. Cek dulu apakah sitasinya relevan dan apakah penarikannya terjadi setelah paper terbit |
| ANGKA SAMA antar paper | 4 pasangan ditandai, 3 di antaranya sesama paper mill | Jarang muncul, contohnya sedikit. Bandingkan tabelnya |
| FRASA JANGGAL | Hampir tidak pernah muncul di kedua kelompok | Bila ada, layak ditanyakan. Bila tidak ada, tidak berarti apa-apa |
| SISA CHATBOT, LINI SEL | Tidak muncul pada paper uji | Bila ada, tanyakan. Penulis bisa saja memakai AI secara sah dan lupa menghapus sisanya |

Kebanyakan paper mill **tidak tertangkap** bila hanya satu paper yang diperiksa. Lama telaah, kalimat klise, dan jumlah sitasi beruntun juga dicoba, tetapi terlalu mirip di kedua kelompok sehingga tidak dipakai.

## Yang dibaca sendiri

- Judul, metode, dan gambar seperti templat: hanya nama gen, penyakit, atau algoritmanya yang berganti.
- Isi yang tidak saling cocok: metode menyebut bahan, alat, atau populasi yang tidak pernah muncul di hasil.
- Sekelompok rujukan yang tidak berhubungan dengan kalimatnya, terutama ke penulis atau jurnal yang sama.
- Urutan primer atau siRNA yang tidak cocok dengan gen yang disebut. Cek lewat BLAST. Cek lini sel di [register ICLAC](https://iclac.org/databases/cross-contaminations/).
- Kontribusi penulis yang tidak masuk akal, atau topik yang jauh dari bidang semua penulisnya.
- Khusus editor, dari data internal jurnal: perubahan penulis setelah diterima, surel penelaah yang bukan milik orangnya, permintaan penelaah tertentu, jawaban penulis yang serupa antar naskah.

## Aturan

- Jangan menyatakan sebuah paper berasal dari paper mill, dan jangan memberi skor atau persentase. Tulis "ada sinyal yang perlu dijelaskan", sebutkan sinyalnya, lalu penjelasan yang wajar.
- Satu sinyal lemah tidak cukup untuk ditindaklanjuti. TEKS SAMA perlu dicek dulu: metode baku, penulis yang sama, atau versi prosiding dari paper yang sama bisa menjelaskannya.
- Jangan memakai negara, kampus, rumah sakit, nama, kemampuan berbahasa Inggris, atau alamat surel gratis sebagai sinyal. Itu menghukum kelompok, bukan menilai paper.
- Paper yang pemberitahuan penarikannya menyebut paper mill boleh ditulis begitu, dengan tautan ke pemberitahuannya. COPE menyarankan jurnal menghindari istilah itu dalam pemberitahuan dan menjelaskan masalahnya secara langsung.
- Tindak lanjut ditujukan ke editor atau penerbit, secara tertutup.
