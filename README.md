# Forensik Naskah

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25650796.svg)](https://doi.org/10.5281/zenodo.25650796)

Versi 1.1.1, purwarupa: belum diuji pada naskah sungguhan.

Memeriksa naskah ilmiah sebelum dikirim: angka yang mustahil, nilai p yang tidak sesuai, pola janggal pada data mentah, dan pernyataan etik yang belum terlihat.

**Pasang di Claude:** aktifkan "Create and edit files" di Settings > Capabilities, buka Customize > Plugins > Add > Upload plugin, lalu pilih berkas ZIP plugin ini. ZIP dari tombol Code > Download ZIP di GitHub bisa langsung dipakai. Unggah naskah dan tulis: "Periksa konsistensi angka dan kelengkapan etik naskah ini." Skripnya tidak memerlukan internet.

**Batas:** hasilnya adalah daftar hal yang perlu dijelaskan penulis, bukan bukti fabrikasi. Salah ketik, pembulatan, dan data kosong bisa menghasilkan temuan yang sama. Naskah yang lolos juga belum tentu datanya asli. Alat ini tidak memeriksa plagiarisme atau manipulasi gambar.

**Privasi:** naskah dan data diproses oleh Claude di akun Anda sendiri. Skrip tidak mengirim apa pun ke layanan lain. Hapus nama dan NIM dari data mentah sebelum diunggah.

**Mencoba skripnya di komputer** dengan Python 3.9 atau lebih baru, tanpa pustaka tambahan:

    python3 skills/forensik-naskah/scripts/periksa_angka.py skills/forensik-naskah/contoh/angka-contoh.csv --data skills/forensik-naskah/contoh/data-contoh.csv

Semua angka dan data di folder contoh adalah buatan, dan sebagian sengaja salah.

**Sitasi:** Benny Sukma Negara. (2026). *Forensik Naskah* (Versi 1.1.1) [Perangkat lunak]. Zenodo. https://doi.org/10.5281/zenodo.25650796

**Lisensi:** [MIT](LICENSE), hak cipta 2026 Benny Sukma Negara. Proyek mandiri, bukan produk resmi Anthropic.
