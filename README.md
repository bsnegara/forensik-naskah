# Forensik Naskah

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25650796.svg)](https://doi.org/10.5281/zenodo.25650796)



Memeriksa naskah ilmiah sebelum dikirim: angka yang mustahil, nilai p yang tidak sesuai, pola janggal pada data mentah, sitasi yang tidak cocok dengan daftar pustaka, referensi yang tidak ditemukan atau sudah ditarik, dan pernyataan etik yang belum terlihat.

**Pasang di Claude:** aktifkan "Create and edit files" di Settings > Capabilities, buka Customize > Plugins > Add > Upload plugin, lalu pilih berkas ZIP plugin ini. ZIP dari tombol Code > Download ZIP di GitHub bisa langsung dipakai. Unggah naskah dan tulis: "Lakukan forensik naskah ini." Untuk satu bagian saja, tulis misalnya "Cek sitasi dan daftar pustakanya."

**Izin internet:** hanya pemeriksaan keberadaan referensi yang memerlukannya. Di Settings > Capabilities, nyalakan "Use the internet while making files", klik "Allowed websites", lalu tambahkan `api.openalex.org` dan `api.crossref.org`. Tanpa izin itu, pemeriksaan lain tetap berjalan dan Claude menawarkan pencarian web untuk referensinya.

**Batas:** hasilnya adalah daftar hal yang perlu dijelaskan penulis, bukan bukti fabrikasi. Salah ketik, pembulatan, dan data kosong bisa menghasilkan temuan yang sama. Naskah yang lolos juga belum tentu datanya asli. Referensi yang tidak ditemukan belum tentu palsu, karena buku dan jurnal nasional sering belum terindeks. Referensi yang cocok belum tentu mendukung kalimat yang mengutipnya. Alat ini tidak memeriksa plagiarisme atau manipulasi gambar.

**Privasi:** naskah dan data diproses oleh Claude di akun Anda sendiri. Pemeriksaan referensi mengirim judul dan DOI dari daftar pustaka ke OpenAlex dan Crossref. Selain itu, skrip tidak mengirim apa pun ke layanan lain. Hapus nama dan NIM dari data mentah sebelum diunggah.

**Mencoba skripnya di komputer** dengan Python 3.9 atau lebih baru, tanpa pustaka tambahan:

    python3 skills/forensik-naskah/scripts/periksa_angka.py skills/forensik-naskah/contoh/angka-contoh.csv --data skills/forensik-naskah/contoh/data-contoh.csv
    python3 skills/forensik-naskah/scripts/periksa_sitasi.py skills/forensik-naskah/contoh/naskah-contoh.txt skills/forensik-naskah/contoh/daftar-contoh.txt
    python3 skills/forensik-naskah/scripts/periksa_pustaka.py skills/forensik-naskah/contoh/daftar-contoh.txt

Angka, data, dan naskah di folder contoh adalah buatan. Daftar pustakanya memakai artikel sungguhan, tetapi satu DOI dan satu entri ganda sengaja dibuat salah.

**Sitasi:** Benny Sukma Negara. (2026). *Forensik Naskah* (Versi 1.1.1) [Perangkat lunak]. Zenodo. https://doi.org/10.5281/zenodo.25650796

**Lisensi:** [MIT](LICENSE), hak cipta 2026 Benny Sukma Negara. Proyek mandiri, bukan produk resmi Anthropic.
