# Forensik Naskah

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25659161.svg)](https://doi.org/10.5281/zenodo.25659161)



Agentic AI untuk memeriksa naskah ilmiah dan paper yang sudah terbit secara super ketat, langsung di Claude.

| Bagian | Yang diperiksa |
| --- | --- |
| Angka dan data | Rerata, simpangan baku, dan persentase yang mustahil; nilai p, t, interval kepercayaan, F1, dan akurasi yang tidak cocok; pola janggal pada data mentah |
| Gambar | Jejak AI di metadata, gambar ganda (juga yang diputar atau dicerminkan), area yang disalin |
| Sitasi dan daftar pustaka | Sitasi tanpa pasangan, referensi yang tidak ditemukan, tidak cocok, atau sudah ditarik |
| Paper terbit | Penarikan, koreksi, pernyataan keprihatinan, rujukan yang sudah ditarik, lalu kritik metode dan klaim |
| Sinyal paper mill | Teks dan angka yang sama antar paper, rujukan yang ditarik, frasa janggal hasil parafrase mesin, sisa keluaran chatbot |
| Etik | Pernyataan yang belum terlihat, misalnya izin komisi etik dan konflik kepentingan |

Setiap temuan diperiksa dua kali, diberi tingkat, dan disertai penjelasan yang wajar. Pertanyaannya merujuk ke INSPECT-SR, REAPPRAISED, ISO 21043, ENFSI, dan COPE ([daftar lengkap](skills/forensik-naskah/referensi/kerangka.md)). Merujuk bukan berarti tersertifikasi.

**Pasang di Claude:** aktifkan "Create and edit files" di Settings > Capabilities, buka Customize > Plugins > Add > Upload plugin, lalu pilih berkas ZIP plugin ini. ZIP dari tombol Code > Download ZIP di GitHub bisa langsung dipakai. Unggah naskah dan tulis: "Lakukan forensik naskah ini." Untuk satu bagian saja, tulis misalnya "Cek sitasi dan daftar pustakanya." Untuk paper terbit, unggah PDF-nya dan tulis: "Kritisi paper ini, DOI-nya 10.xxxx/yyyy."

**Izin internet:** hanya pemeriksaan referensi dan rekam jejak paper terbit yang memerlukannya. Di Settings > Capabilities, nyalakan "Use the internet while making files", klik "Allowed websites", lalu tambahkan `api.openalex.org` dan `api.crossref.org`. Tanpa izin itu, pemeriksaan lain tetap berjalan dan Claude menawarkan pencarian web untuk referensinya.

**Batas:** hasilnya adalah daftar hal yang perlu dijelaskan penulis, bukan bukti fabrikasi. Salah ketik, pembulatan, dan data kosong bisa menghasilkan temuan yang sama. Naskah yang lolos juga belum tentu datanya asli. Referensi yang tidak ditemukan belum tentu palsu, karena buku dan jurnal nasional sering belum terindeks. Referensi yang cocok belum tentu mendukung kalimat yang mengutipnya. Gambar tanpa jejak AI belum tentu asli, karena metadata mudah hilang, dan sebagian area salinan bisa luput. Sinyal paper mill bukan bukti: pada uji dengan 461 paper yang ditarik karena paper mill, kebanyakan tidak tertangkap bila diperiksa satu per satu. Alat ini tidak memeriksa plagiarisme.

**Privasi:** naskah dan data diproses oleh Claude di akun Anda sendiri. Pemeriksaan referensi mengirim judul dan DOI ke OpenAlex dan Crossref. Selain itu, skrip tidak mengirim apa pun ke layanan lain. Hapus nama dan NIM dari data mentah sebelum diunggah.

**Mencoba skripnya di komputer** dengan Python 3.9 atau lebih baru. Hanya pemeriksaan gambar yang memerlukan pustaka tambahan (Pillow dan numpy, serta poppler untuk PDF):

    python3 skills/forensik-naskah/scripts/periksa_angka.py skills/forensik-naskah/contoh/angka-contoh.csv --data skills/forensik-naskah/contoh/data-contoh.csv
    python3 skills/forensik-naskah/scripts/periksa_sitasi.py skills/forensik-naskah/contoh/naskah-contoh.txt skills/forensik-naskah/contoh/daftar-contoh.txt
    python3 skills/forensik-naskah/scripts/periksa_pustaka.py skills/forensik-naskah/contoh/daftar-contoh.txt
    python3 skills/forensik-naskah/scripts/periksa_terbitan.py 10.1136/bmj.n71
    python3 skills/forensik-naskah/scripts/periksa_gambar.py naskah.docx
    python3 skills/forensik-naskah/scripts/periksa_papermill.py paper-a.txt paper-b.txt

Angka, data, dan naskah di folder contoh adalah buatan. Daftar pustakanya memakai artikel sungguhan, tetapi satu DOI dan satu entri ganda sengaja dibuat salah.

**Sitasi:** Benny Sukma Negara. (2026). *Forensik Naskah* (Versi 1.3.0) [Perangkat lunak]. Zenodo. https://doi.org/10.5281/zenodo.25659161

**Lisensi:** [MIT](LICENSE), hak cipta 2026 Benny Sukma Negara. Proyek mandiri, bukan produk resmi Anthropic.
