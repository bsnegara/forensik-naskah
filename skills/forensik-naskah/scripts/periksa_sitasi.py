#!/usr/bin/env python3
"""Cocokkan sitasi di dalam teks dengan daftar pustaka. Hanya butuh Python 3.9+, tanpa internet.

Pakai:  python periksa_sitasi.py naskah.txt daftar.txt [--csv hasil.csv] [--penulis "Negara; Santoso"]

naskah.txt  isi naskah tanpa daftar pustaka
daftar.txt  daftar pustaka, satu referensi per baris; nomor [1] atau 1. boleh ada
Gaya nama-tahun (APA, Harvard) dan gaya nomor [1] dikenali sendiri.
"""
import argparse, collections, csv, datetime, difflib, re, sys, unicodedata

TAHUN = r'(?<![\d-])(?:1[6-9]|20)\d{2}(?!\d)'
TANGGAL = rf'(?:{TAHUN}[a-z]?|n\.\s?d\.|t\.\s?t\.)'
PARTIKEL = r"(?:van|von|der|den|de|del|della|da|dos|di|la|le|el|al|bin|binti|ten|ter)"
KATA = r"(?:[^\W\d_a-z]['’]?[\w'’\-‐]*)"
NAMA = rf"(?:(?:{PARTIKEL}\s+)*{KATA}(?:\s+(?:{PARTIKEL}\s+|of\s+|for\s+|and\s+)*{KATA}){{0,6}})"
DKK = r'(?:et\.?\s*al\.?|dkk\.?|and\s+colleagues|and\s+others)'
NARATIF = re.compile(
    rf"({NAMA})((?:\s*,\s*{NAMA})*\s*,?\s*(?:&|and|dan)\s+{NAMA}|\s*,?\s*{DKK})?(?:['’]s)?"
    rf"\s*[(\[]\s*({TANGGAL}(?:\s*[,;&]\s*{TANGGAL})*)(?=\s*[,;:)\]])")
KURUNG = re.compile(rf'[(\[]([^()\[\]]*?{TANGGAL}[^()\[\]]*)[)\]]')
POTONG = re.compile(rf'^(.*?)[\s,]+({TANGGAL}(?:\s*(?:,|&|and|dan)\s*(?:{TANGGAL}|[a-z]\b))*)', re.S)
NOMOR = re.compile(r'\[(\d{1,3}(?:\s*[,;–—-]\s*\d{1,3})*)\]')
AWALAN = re.compile(r'^(?:lihat(?: juga)?|see(?: also)?|misalnya|contohnya|e\.?\s?g\.?|cf\.|bdk\.|seperti|'
                    r'such as|for example|menurut|oleh|by|and|dan|in|dalam)[\s,:]+', re.I)


BULAN = re.compile(r'\b(?:jan(?:uar[iy])?|feb(?:ruar[iy])?|mar(?:et|ch)?|apr(?:il)?|mei|may|jun[ie]?|jul[iy]?|'
                   r'agustus|aug(?:ust)?|sept?(?:ember)?|o[kc]t(?:ober)?|nov(?:ember)?|de[sc](?:ember)?)\b', re.I)


def rapikan_nama(s):
    """Buang 's milik dan inisial di belakang nama: "Kim B" menjadi "Kim"."""
    s = re.sub(r"['’]s?$", '', s.strip(' .:,'))
    return re.sub(r'(?<=\w\w)(?:\s+(?:[A-Z]\.?-?){1,3})+$', '', s)


def datar(s):
    s = re.sub(r"['’‘`]", '', s or '')
    s = re.sub('[\u2010-\u2015]', '-', s).translate(str.maketrans('øØłŁđĐıßæÆ', 'oOlLdDisaA'))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.findall(r'[a-z0-9]+', s)


def baca_daftar(teks):
    refs = []
    for baris in teks.splitlines():
        m = re.match(r'^\s*(?:\[(\d+)\]|(\d{1,3})[.)]\s)?\s*(.+)', baris)
        if not m or len(m[3].strip()) < 20:
            continue
        isi = m[3].strip()
        th = re.search(rf'\(\s*({TANGGAL})[^)]*\)', isi) or re.search(rf'\b({TAHUN}[a-z]?)\b', isi)
        kepala = isi[:th.start()] if th else isi
        # "Suyanto, S., ..." memakai koma; "Suyanto. (2017)" dan nama lembaga tidak
        pertama = re.split(r',|\.\s|\s&\s|\sdan\s|\sand\s|\(', kepala)[0]
        # gaya Vancouver: "Page MJ, McKenzie JE"
        pertama = re.sub(r'\s+[A-Z]{1,3}$', '', re.sub(r'\[.*?\]', '', pertama).strip())
        refs.append({'no': int(m[1] or m[2] or len(refs) + 1), 'teks': isi, 'kepala': kepala,
                     'kunci': datar(pertama), 'tahun': re.sub(r'\s', '', th[1]) if th else ''})
    return refs


def cocok_nama(nama, ref):
    """Nama di teks sama dengan nama belakang penulis pertama atau nama lembaga."""
    a, b = datar(nama), ref['kunci']
    if not a or not b:
        return False
    if a == b or len(a) > len(b) and a[-len(b):] == b or len(b) > len(a) and b[-len(a):] == a:
        return True
    # singkatan lembaga: WHO untuk World Health Organization
    singkat = ''.join(w[0] for w in b if w not in ('of', 'for', 'and', 'the', 'dan'))
    return len(a[-1]) >= 3 and a[-1] == singkat


def pecah_tahun(s):
    hasil, induk = [], ''
    for x in re.findall(rf'{TANGGAL}|\b[a-z]\b', s):
        if len(x) == 1:
            hasil.append(induk + x)
        else:
            hasil.append(re.sub(r'\s', '', x))
            induk = x[:4]
    return hasil


def ambil_sitasi(teks):
    """(nama, tahun, kutipan asli, sekunder) untuk setiap sitasi nama-tahun."""
    # "(World Health Organization [WHO], 2020)": singkatan di dalam kurung dibuang
    teks = re.sub(r'(?<=\w)\s*[\[(][A-Z][A-Za-z-]{1,11}[\])](?=\s*[,;)(])', '', teks)
    hasil, terpakai = [], []
    for m in NARATIF.finditer(teks):
        nama = rapikan_nama(AWALAN.sub('', m[1]))
        if BULAN.search(nama.split()[-1]) and len(nama.split()) < 3 and not m[2]:
            continue
        # "Piaget (1952, dalam Santrock, 2011)": yang dibaca adalah Santrock
        lanjut = re.match(rf'\s*,?\s*(?:dalam|dikutip dari|as cited in|cited in)\s+([^()]*?{TANGGAL})', teks[m.end():])
        for t in pecah_tahun(m[3]):
            hasil.append((nama, t, ' '.join(m[0].split()) + ')', bool(lanjut)))
        if lanjut:
            hasil += ambil_sitasi(f'({lanjut[1]})')
        terpakai.append((m.start(3), m.end(3)))
    for m in KURUNG.finditer(teks):
        if any(a <= m.start(1) + 2 and m.start(1) <= b for a, b in terpakai):
            continue
        nama_lalu = ''
        # titik koma memisahkan sitasi; sebagian jurnal memakai koma setelah tahun
        for bagian in re.split(rf';|(?<=\d),\s*(?={PARTIKEL}?\s*[^\W\d_a-z])|(?<=\d[a-z]),\s*(?={PARTIKEL}?\s*[^\W\d_a-z])', m[1]):
            pecahan = re.split(r'\b(?:dalam|dikutip dari|as cited in|cited in)\b', bagian)
            for i, p in enumerate(pecahan):
                k = POTONG.match(p.strip())
                if not k:
                    # "(Page, 2019; 2021)": tahun tanpa nama mengikuti nama sebelumnya
                    if nama_lalu and re.match(rf'^\s*{TANGGAL}', p):
                        for t in pecah_tahun(p):
                            hasil.append((nama_lalu, t, f'{nama_lalu}, {t}', False))
                    continue
                nama = k[1].strip()
                for _ in range(3):
                    nama = AWALAN.sub('', nama)
                nama = re.split(rf',|&|\band\b|\bdan\b|\b{DKK}', nama)[0]
                nama = rapikan_nama(nama)
                if re.search(r'\d|:|\b(?:no|nr|nomor|number|versi|version|approval)\b', nama, re.I):
                    continue
                if not re.match(rf'^(?:{PARTIKEL}\s+)*[^\W\d_a-z]', nama) or len(nama) > 80 \
                        or re.fullmatch(BULAN.pattern + r'\W*(?:' + BULAN.pattern + r')?', nama, re.I):
                    continue
                nama_lalu = nama
                for t in pecah_tahun(k[2]):
                    hasil.append((nama, t, ' '.join(p.split()), len(pecahan) > 1 and i == 0))
    return hasil


def rentang_nomor(s):
    n = []
    for x in re.split(r'[,;]', s):
        a = [int(v) for v in re.findall(r'\d+', x)]
        n += range(a[0], a[1] + 1) if len(a) == 2 and a[0] <= a[1] <= a[0] + 100 else a
    return n


def periksa_nama_tahun(teks, refs):
    temuan, dipakai, dilihat = [], set(), set()
    semua = ambil_sitasi(teks)
    for nama, tahun, asli, sekunder in semua:
        senama = [i for i, r in enumerate(refs) if datar(nama) == r['kunci']]
        if not senama:
            # "Mael and Ashforth" dua orang; lembaga ber-"and" sudah tertangkap di atas
            utama = re.split(r'\s(?:and|dan)\s', nama)[0]
            senama = [i for i, r in enumerate(refs) if cocok_nama(utama, r)]
        pas = [i for i in senama if refs[i]['tahun'] == tahun]
        if not pas and tahun[-1:].isalpha() and tahun[:4].isdigit():
            pas = [i for i in senama if refs[i]['tahun'] == tahun[:4]]
        kembar = [i for i in senama if refs[i]['tahun'][:4] == tahun[:4] and refs[i]['tahun'] != tahun]
        if pas:
            dipakai.update(pas)
        kunci = (tuple(datar(nama)), tahun)
        if kunci in dilihat:
            continue
        dilihat.add(kunci)
        if len(pas) > 1:
            orang = {re.sub(r'\W', '', refs[i]['kepala']).lower() for i in pas}
            if len(orang) == 1:
                temuan.append(('AMBIGU', asli, f'{len(pas)} referensi berpenulis dan bertahun sama. '
                               f'Bedakan dengan {tahun[:4]}a dan {tahun[:4]}b, di teks dan di daftar.'))
        elif not pas and kembar and not tahun[-1:].isalpha():
            dipakai.update(kembar)
            temuan.append(('AMBIGU', asli, 'Daftar memakai ' + ', '.join(sorted(refs[i]['tahun'] for i in kembar))
                           + '; di teks tanpa huruf pembeda.'))
        elif not pas and senama:
            if len(senama) == 1:
                dipakai.update(senama)  # sudah dilaporkan di sini, jangan dua kali
            temuan.append(('TAHUN BERBEDA', asli, 'Di daftar pustaka: ' + '; '.join(
                refs[i]['teks'][:70] for i in senama[:3])))
        elif not pas and sekunder:
            temuan.append(('SITASI SEKUNDER', asli, 'Sumber asli tidak perlu ada di daftar, tetapi sebaiknya dibaca langsung.'))
        elif not pas:
            mirip = [r for r in refs if r['kunci'] and difflib.SequenceMatcher(
                None, datar(nama)[-1:], r['kunci'][-1:]).ratio() < 1 and difflib.SequenceMatcher(
                None, (datar(nama) or [''])[-1], r['kunci'][-1]).ratio() >= 0.8 and r['tahun'][:4] == tahun[:4]]
            temuan.append(('TIDAK ADA DI DAFTAR', asli, f'Mungkin salah eja: {mirip[0]["teks"][:70]}' if mirip else ''))
    return len(semua), temuan, dipakai


def periksa_nomor(teks, refs):
    temuan, dipakai, urutan = [], set(), []
    letak = {r['no']: i for i, r in enumerate(refs)}
    semua = [n for m in NOMOR.finditer(teks) for n in rentang_nomor(m[1]) if n]
    for n in semua:
        if n in letak:
            dipakai.add(letak[n])
        if n not in urutan:
            urutan.append(n)
            if n not in letak:
                temuan.append(('TIDAK ADA DI DAFTAR', f'[{n}]', f'Daftar pustaka berisi {len(refs)} referensi.'))
    lompat = next((n for a, n in zip([0] + urutan, urutan) if n > max([0] + urutan[:urutan.index(n)]) + 1), None)
    if lompat:
        temuan.append(('URUTAN', f'[{lompat}]', 'Muncul sebelum nomor yang lebih kecil. Betulkan bila gayanya mengikuti urutan kemunculan.'))
    return len(semua), temuan, dipakai


def periksa_kembar(refs):
    temuan, judul = [], []
    for r in refs:
        ekor = r['teks'][len(r['kepala']):]
        doi = re.search(r'10\.\d{4,9}/[^\s"<>]+', r['teks'])
        judul.append((datar(re.sub(r'https?://\S+|doi:\S+', '', ekor))[:14], doi[0].rstrip('.,;)').lower() if doi else ''))
    for i, (a, da) in enumerate(judul):
        for j in range(i + 1, len(judul)):
            b, db = judul[j]
            if da and da == db or refs[i]['kunci'] == refs[j]['kunci'] and len(a) > 5 and \
                    difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.9:
                temuan.append(('KEMBAR DI DAFTAR', refs[i]['teks'][:70],
                               f'Referensi {refs[i]["no"]} dan {refs[j]["no"]} tampak sama.'))
    return temuan


def profil(refs, penulis, kini):
    th = [int(r['tahun'][:4]) for r in refs if r['tahun'][:4].isdigit()]
    baris = []
    if th:
        baru = sum(kini - t <= 5 for t in th)
        baris.append(f'Terbit 5 tahun terakhir: {baru} dari {len(th)} referensi bertahun ({100 * baru / len(th):.0f}%).')
        if max(th) > kini:
            baris.append(f'Ada tahun terbit di masa depan: {max(th)}.')
    for p in filter(None, (x.strip() for x in penulis.split(';'))):
        n = sum(set(datar(p)) <= set(datar(r['kepala'])) for r in refs)
        baris.append(f'Referensi dengan nama "{p}" di deretan penulis: {n} dari {len(refs)} ({100 * n / len(refs):.0f}%).')
    return baris


def main():
    p = argparse.ArgumentParser()
    p.add_argument('naskah')
    p.add_argument('daftar')
    p.add_argument('--csv')
    p.add_argument('--penulis', default='', help='nama belakang penulis naskah, dipisah titik koma')
    a = p.parse_args()
    teks = unicodedata.normalize('NFC', open(a.naskah, encoding='utf-8-sig').read())
    refs = baca_daftar(unicodedata.normalize('NFC', open(a.daftar, encoding='utf-8-sig').read()))
    if not refs:
        sys.exit('Tidak ada referensi yang terbaca.')
    bernomor = len(NOMOR.findall(teks)) > len(ambil_sitasi(teks))
    jumlah, temuan, dipakai = (periksa_nomor if bernomor else periksa_nama_tahun)(teks, refs)
    if not jumlah:
        sys.exit('Tidak ada sitasi yang terbaca di naskah. Pastikan naskah.txt berisi isi naskah.')
    for i, r in enumerate(refs):
        if i not in dipakai:
            temuan.append(('TIDAK DISITASI', r['teks'][:90], ''))
    temuan += periksa_kembar(refs)
    hitung = collections.Counter(t[0] for t in temuan)
    print(f'Gaya {"nomor" if bernomor else "nama-tahun"}: {jumlah} sitasi di teks, {len(refs)} referensi, '
          f'{len(temuan)} temuan' + (': ' + ', '.join(f'{k} {v}' for k, v in hitung.items()) if temuan else '') + '.\n')
    for s, asli, ket in temuan:
        print(f'{s} | {asli}' + (f'\n    {ket}' if ket else ''))
    print('\nProfil daftar pustaka')
    for b in profil(refs, a.penulis, datetime.date.today().year):
        print('- ' + b)
    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows([('temuan', 'tertulis', 'keterangan')] + temuan)


if __name__ == '__main__':
    main()
