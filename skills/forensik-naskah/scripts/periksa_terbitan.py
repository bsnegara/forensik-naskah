#!/usr/bin/env python3
"""Rekam jejak paper yang sudah terbit, dari OpenAlex dan Crossref. Hanya butuh Python 3.9+.

Pakai:  python periksa_terbitan.py 10.xxxx/yyyy [--csv rujukan-bermasalah.csv]

Memeriksa penarikan, koreksi, dan pernyataan keprihatinan (expression of concern) atas paper itu,
rujukan yang sudah ditarik, porsi sitasi diri, lama proses telaah, serta letak naskah bebas aksesnya.
"""
import argparse, csv, datetime, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from periksa_pustaka import LayananGagal, ambil, jaringan_terbuka, rapikan_doi

OA = 'https://api.openalex.org/works'
JENIS = {'retraction': 'PENARIKAN', 'removal': 'PENARIKAN', 'withdrawal': 'PENARIKAN',
         'partial_retraction': 'PENARIKAN SEBAGIAN', 'expression_of_concern': 'PERNYATAAN KEPRIHATINAN',
         'correction': 'KOREKSI', 'corrigendum': 'KOREKSI', 'erratum': 'KOREKSI', 'reinstatement': 'PEMULIHAN'}


def crossref(doi):
    r = ambil(f'https://api.crossref.org/works/{urllib.parse.quote(doi, safe="/")}')
    return (r or {}).get('message') or {}


def tanggal(x):
    d = ((x or {}).get('date-parts') or [[None]])[0]
    return '-'.join(f'{v:02d}' for v in d if v) if d and d[0] else ''


def pemberitahuan(m):
    """(tanggal, jenis, doi pemberitahuan) dari Crossref, termasuk data Retraction Watch."""
    hasil = {}
    for u in m.get('updated-by') or []:
        j = JENIS.get((u.get('type') or '').lower(), (u.get('label') or 'PEMBARUAN').upper())
        t = tanggal(u.get('updated'))
        k = (j, u.get('DOI', ''))
        hasil[k] = min(hasil.get(k, t), t)
    return sorted((t, j, d) for (j, d), t in hasil.items())


def rujukan(karya, m):
    """Semua rujukan yang tercatat di OpenAlex atau Crossref."""
    ids = [w.rsplit('/', 1)[-1] for w in karya.get('referenced_works') or []]
    dois = {rapikan_doi(r['DOI']).lower() for r in m.get('reference') or [] if r.get('DOI')}
    kolom = 'select=id,doi,title,publication_year,is_retracted,authorships&per-page=50'
    alamat = [f'{OA}?filter=openalex:{"|".join(ids[i:i + 50])}&{kolom}' for i in range(0, len(ids), 50)]
    with ThreadPoolExecutor(4) as p:
        hasil = [w for r in p.map(ambil, alamat) for w in (r or {}).get('results', [])]
        ada = {(w.get('doi') or '').replace('https://doi.org/', '').lower() for w in hasil}
        # koma dan garis tegak punya arti khusus di filter OpenAlex
        sisa = sorted(d for d in dois - ada if ',' not in d and '|' not in d)
        alamat = [f'{OA}?filter=doi:{urllib.parse.quote("|".join(sisa[i:i + 25]), safe="|/:")}&{kolom}'
                  for i in range(0, len(sisa), 25)]
        hasil += [w for r in p.map(ambil, alamat) for w in (r or {}).get('results', [])]
    return list({w['id']: w for w in hasil}.values())


def lama_telaah(m):
    """Tanggal diterima dan disetujui, bila penerbit menyetorkannya ke Crossref."""
    t = {}
    for a in m.get('assertion') or []:
        nama = f'{a.get("name", "")} {a.get("label", "")}'.lower()
        v = re.search(r'\d{4}-\d{2}-\d{2}', str(a.get('value')))
        if not v:
            for pola in ('%d %B %Y', '%B %d, %Y', '%d %b %Y'):
                try:
                    v = datetime.datetime.strptime(str(a.get('value')).strip(), pola).date()
                    break
                except ValueError:
                    pass
        else:
            v = datetime.date.fromisoformat(v[0])
        if v:
            for k in ('received', 'accepted'):
                if k in nama and 'revis' not in nama:
                    t.setdefault(k, v)
    return t


def main():
    p = argparse.ArgumentParser()
    p.add_argument('doi')
    p.add_argument('--csv')
    a = p.parse_args()
    m = re.search(r'10\.\d{4,9}/\S+', a.doi)
    if not m:
        sys.exit('DOI tidak terbaca. Contoh: 10.1136/bmj.n71')
    doi = rapikan_doi(m[0])
    if not jaringan_terbuka():
        print('JARINGAN DITUTUP: api.openalex.org dan api.crossref.org tidak bisa dijangkau.')
        sys.exit(3)
    kurang = []
    try:
        karya = ambil(f'{OA}/doi:{urllib.parse.quote(doi, safe="/")}') or {}
    except LayananGagal:
        karya = {}
        kurang.append('OpenAlex')
    try:
        c = crossref(doi)
    except LayananGagal:
        c = {}
        kurang.append('Crossref')
    if not karya and not c:
        sys.exit('Belum bisa diperiksa: layanan gagal dihubungi. Ulangi nanti.' if kurang
                 else 'DOI tidak terdaftar di OpenAlex maupun Crossref.')
    jurnal = ((karya.get('primary_location') or {}).get('source') or {}).get('display_name') or \
        ' '.join((c.get('container-title') or [])[:1])
    print(karya.get('title') or ' '.join(c.get('title') or []))
    print(f'{jurnal or "jurnal tidak tercatat"}, {karya.get("publication_date") or tanggal(c.get("issued"))}. https://doi.org/{doi}')
    if kurang:
        print(f'PERHATIAN: {", ".join(kurang)} gagal dihubungi, jadi hasil di bawah belum lengkap.')

    print('\nStatus terbitan')
    kabar = pemberitahuan(c)
    for t, j, d in kabar:
        print(f'- {j} {t}: https://doi.org/{d}')
    if karya.get('is_retracted') and not any(j.startswith('PENARIKAN') for _, j, _ in kabar):
        print('- PENARIKAN menurut OpenAlex; pemberitahuannya tidak ada di Crossref. Cek halaman jurnal.')
    if not kabar and not karya.get('is_retracted'):
        print('- Tidak ada penarikan, koreksi, atau pernyataan keprihatinan yang tercatat.')
    t = lama_telaah(c)
    if len(t) == 2:
        print(f'- Diterima redaksi {t["received"]}, disetujui {t["accepted"]}: {(t["accepted"] - t["received"]).days} hari.')
    print(f'- Diskusi pembaca, buka sendiri: https://pubpeer.com/search?q={urllib.parse.quote(doi)}')

    print('\nRujukan')
    try:
        r = rujukan(karya, c)
    except LayananGagal:
        r = None
        print('- Belum bisa diperiksa, layanan gagal dihubungi.')
    ditarik = []
    if r:
        total = max(c.get('reference-count') or 0, len(r))
        print(f'- {len(r)} dari {total} rujukan ditemukan di basis data.')
        ditarik = [w for w in r if w.get('is_retracted')]
        terbit = karya.get('publication_date') or tanggal(c.get('issued'))
        baris = []
        for w in ditarik:
            d = (w.get('doi') or '').replace('https://doi.org/', '')
            try:
                kapan = next((x for x, j, _ in pemberitahuan(crossref(d)) if j == 'PENARIKAN'), '') if d else ''
            except LayananGagal:
                kapan = ''
            ket = 'tanggal penarikan tidak diketahui' if not kapan else \
                f'ditarik {kapan}, ' + ('SEBELUM paper ini terbit' if kapan < terbit else 'setelah paper ini terbit')
            baris.append([w.get('title'), d, ket])
            print(f'- RUJUKAN DITARIK: {w.get("title")} https://doi.org/{d} ({ket})')
        if len(ditarik) >= 2:
            print('- Dua atau lebih rujukan yang ditarik jarang terjadi. Baca referensi/papermill.md dan cek apakah sitasinya relevan.')
        if not ditarik:
            print('- Tidak ada rujukan yang tercatat ditarik.')
        penulis = {x['author']['id'] for x in karya.get('authorships') or [] if x['author'].get('id')}
        if penulis:
            diri = sum(bool(penulis & {x['author'].get('id') for x in w.get('authorships') or []}) for w in r)
            print(f'- Sitasi diri (minimal satu penulis sama): {diri} dari {len(r)} ({100 * diri / len(r):.0f}%).')
        if a.csv:
            with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
                csv.writer(f).writerows([['judul', 'doi', 'keterangan']] + baris)
    elif r is not None:
        print('- Daftar rujukannya tidak tersedia di basis data. Pakai periksa_pustaka.py pada daftar pustaka papernya.')

    buka = karya.get('best_oa_location') or {}
    print('\nNaskah lengkap')
    print('- ' + (f'Bebas akses: {buka.get("pdf_url") or buka.get("landing_page_url")}' if buka else
                  'Tidak ada versi bebas akses yang tercatat. Minta pengguna mengunggah berkas yang diperolehnya secara sah.'))


if __name__ == '__main__':
    main()
