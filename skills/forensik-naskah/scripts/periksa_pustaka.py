#!/usr/bin/env python3
"""Cek daftar pustaka terhadap OpenAlex dan Crossref. Hanya butuh Python 3.9+.

Pakai:  python periksa_pustaka.py daftar.txt [--csv hasil.csv]
Masukan: .bib, atau teks dengan satu referensi per baris.
"""
import argparse, csv, difflib, json, re, sys, time, unicodedata
import urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

DOI = re.compile(r'10\.\d{4,9}/[^\s"<>{}]+', re.I)
ARXIV = re.compile(r'arxiv(?:\.org/(?:abs|pdf)/|[:.\s]\s*)(\d{4}\.\d{4,5})', re.I)
YEAR = re.compile(r'\b(?:19|20)\d{2}\b')
KECIL = {'the', 'a', 'an', 'of', 'and', 'in', 'on', 'for', 'to', 'with', 'by', 'dan',
         'di', 'pada', 'untuk', 'dengan', 'dalam', 'yang', 'dari', 'terhadap'}


class LayananGagal(Exception):
    pass


def ambil(url):
    """JSON, None bila 404. LayananGagal bila layanan tidak bisa dihubungi."""
    sebab = ''
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'forensik-naskah/1.2'})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            sebab = f'HTTP {e.code}'
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            sebab = str(e)
        if i < 2:
            time.sleep(1.5 * (i + 1))
    raise LayananGagal(sebab)


def jaringan_terbuka():
    """False bila kedua basis data tidak bisa dijangkau sama sekali."""
    for url in ('https://api.openalex.org/works?per-page=1&select=id', 'https://api.crossref.org/works?rows=0'):
        try:
            with urllib.request.urlopen(url, timeout=15):
                return True
        except urllib.error.HTTPError as e:
            if e.code not in (403, 407):
                return True
        except OSError:
            pass
    return False


def kata(s):
    s = re.sub(r"['’‘`]", '', s or '')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return [w for w in re.findall(r'[a-z0-9]+', s) if w not in KECIL]


def mirip(a, b):
    return difflib.SequenceMatcher(None, kata(a), kata(b), autojunk=False).ratio()


def cari_doi(s):
    """DOI yang tertulis; bila hanya ada nomor arXiv, DOI arXiv-nya."""
    d = DOI.search(s)
    if d:
        return rapikan_doi(d[0])
    x = ARXIV.search(s)
    return f'10.48550/arxiv.{x[1]}' if x else ''


def rapikan_doi(d):
    d = d.rstrip('.,;')
    while d.endswith(')') and d.count(')') > d.count('('):
        d = d[:-1].rstrip('.,;')
    return d


def baca_bib(teks):
    for m in re.finditer(r'@(\w+)\s*\{', teks):
        if m[1].lower() in ('comment', 'string', 'preamble'):
            continue
        i, dalam = m.end(), 1
        while i < len(teks) and dalam:
            dalam += {'{': 1, '}': -1}.get(teks[i], 0)
            i += 1
        isi = teks[m.end():i - 1]

        def f(nama):
            k = re.search(rf'(?<!\w){nama}\s*=\s*', isi, re.I)
            if not k:
                return ''
            j, d = k.end(), 0
            awal = j
            kutip = isi[j:j + 1] == '"'
            while j < len(isi):
                c = isi[j]
                d += {'{': 1, '}': -1}.get(c, 0)
                if d == 0 and j > awal and (c == '"' if kutip else c == ','):
                    break
                j += 1
            return re.sub(r'\s+', ' ', re.sub(r'[{}"]', '', isi[awal:j])).strip()
        a, j, t, d = f('author'), f('title'), f('year'), f('doi') or f('eprint')
        yield {'teks': f'{a} ({t}). {j}. {d}', 'judul': j, 'tahun': t,
               'doi': cari_doi(d) or cari_doi(f'arxiv:{d}')}


def baca_teks(teks):
    for b in teks.splitlines():
        b = re.sub(r'^\s*(\[\d+\]|\d+[.)]|[-*•])\s*', '', b).strip()
        if len(b) < 20:
            continue
        tanpa = re.sub(r'(https?://\S+|doi:\s*\S+)', '', b, flags=re.I)
        q = re.search(r'["“](.{10,}?)[,.]?["”]', tanpa)
        apa = re.search(r'\(((?:19|20)\d{2})[a-z]?[^)]*\)\.?\s*(.{10,}?[^.])(?:[.?!]\s|[.?!]?$)', tanpa)
        if apa and not re.match(r'["“]', apa[2]):
            judul = apa[2]
        elif q:
            judul = q[1]
        else:
            judul = max(re.split(r'\.\s', tanpa), key=len)
        # buang keterangan edisi, [Skripsi], dan nomor arXiv dari judul
        judul = re.sub(r'\s*(\[[^\]]*(\]|$)|\((?=[^)]*(\bed\b|edisi|arxiv|vol\.))[^)]*(\)|$))', '', judul,
                       flags=re.I).strip() or judul
        th = apa[1] if apa else (YEAR.findall(tanpa) or [''])[-1]
        yield {'teks': b, 'judul': judul, 'tahun': th, 'doi': cari_doi(b)}


def terbitan(vol, no, hal):
    return ', '.join(x for x in (f'vol. {vol}' if vol else '', f'no. {no}' if no else '',
                                 f'hal. {hal}' if hal else '') if x)


def dari_openalex(w):
    a, i = w.get('authorships') or [], w.get('biblio') or {}
    return {'judul': w.get('title') or '', 'tahun': w.get('publication_year'),
            'penulis': a[0]['author']['display_name'] if a else '',
            'doi': (w.get('doi') or '').replace('https://doi.org/', ''),
            'ditarik': bool(w.get('is_retracted')),
            'terbitan': terbitan(i.get('volume'), i.get('issue'), '-'.join(
                dict.fromkeys(x for x in (i.get('first_page'), i.get('last_page')) if x))), 'sumber': 'OpenAlex'}


def tahun_crossref(m, nama):
    return ((m.get(nama) or {}).get('date-parts') or [[None]])[0][0]


def dari_crossref(m):
    a = (m.get('author') or [{}])[0]
    t = ' '.join((m.get('title') or [])[:1])
    th = tahun_crossref(m, 'issued')
    return {'judul': t, 'tahun': th, 'penulis': a.get('family') or a.get('name', ''),
            'doi': m.get('DOI', ''), 'ditarik': t.upper().startswith('RETRACTED'),
            'terbitan': terbitan(m.get('volume'), m.get('issue'), m.get('page')),
            'sumber': 'Crossref'}


KOLOM = 'select=title,publication_year,authorships,doi,is_retracted,biblio'


def lewat_doi(doi):
    q, gagal = urllib.parse.quote(doi, safe='/'), 0
    for url, ubah in (
            (f'https://api.openalex.org/works/doi:{q}?{KOLOM}', dari_openalex),
            (f'https://api.crossref.org/works/{q}', dari_crossref)):
        try:
            r = ambil(url)
        except LayananGagal:
            gagal += 1
            continue
        if r:
            return ubah(r.get('message', r))
    if gagal:
        raise LayananGagal('basis data tidak lengkap')
    return None


def tahun_lain(doi):
    """Semua tahun menurut Crossref: daring, cetak, dan acara konferensi."""
    try:
        r = ambil(f'https://api.crossref.org/works/{urllib.parse.quote(doi, safe="/")}')
    except LayananGagal:
        return set()
    m = (r or {}).get('message') or {}
    th = {tahun_crossref(m, k) for k in ('issued', 'published-print', 'published-online')}
    th.add(tahun_crossref(m.get('event') or {}, 'start'))
    return th - {None}


def lewat_judul(ref):
    judul = ref['judul']
    q, gagal, calon = urllib.parse.quote(' '.join(re.findall(r'\w+', judul))[:300]), 0, []
    for url, ubah, ambil_isi in (
            (f'https://api.openalex.org/works?filter=title.search:{q}&per-page=5&{KOLOM}',
             dari_openalex, lambda r: r['results']),
            (f'https://api.crossref.org/works?query.bibliographic={q}&rows=5',
             dari_crossref, lambda r: r['message']['items'])):
        try:
            r = ambil(url)
        except LayananGagal:
            gagal += 1
            continue
        calon += [ubah(w) for w in ambil_isi(r)] if r else []
        if calon and max(mirip(judul, c['judul']) for c in calon) >= 0.9:
            break
    if calon:
        # judul sama bisa punya beberapa rekaman; pilih yang paling sedikit bedanya
        c = min(calon, key=lambda c: (len(beda(ref, c)), -mirip(judul, c['judul'])))
        m = mirip(judul, c['judul'])
        if m >= 0.9 or (m >= 0.6 and penulis_ada(ref, c)):
            return c
    if gagal:
        raise LayananGagal('basis data tidak lengkap')
    return None


def penulis_ada(ref, c):
    di_ref = set(kata(ref['teks'].replace(ref['judul'], ' ')))
    nama = kata(c['penulis'])
    # sebagian rekaman menulis nama menyatu, misalnya "BergstraJames"
    return bool(set(nama[-2:]) & di_ref) or any(
        len(w) >= 5 and len(n) > len(w) and n.startswith(w) for n in nama for w in di_ref)


def beda(ref, c):
    """Daftar ketidakcocokan antara referensi dan rekaman basis data."""
    b = []
    judul = re.sub(r'^RETRACTED:?\s*', '', c['judul'], flags=re.I)
    inti = re.split(r'[:?]', judul)[0]
    ada = penulis_ada(ref, c)
    utuh = ada and f" {' '.join(kata(judul))} " in f" {' '.join(kata(ref['teks']))} "
    if not utuh and max(mirip(ref['judul'], judul), mirip(re.split(r'[:?]', ref['judul'])[0], inti)
           if ada and len(kata(inti)) >= 4 else 0) < 0.85:
        b.append(f'judul di basis data: "{c["judul"]}"')
    if c['tahun'] and ref['tahun'] and abs(int(c['tahun']) - int(ref['tahun'])) > 1:
        b.append(f'tahun di basis data: {c["tahun"]}')
    if c['penulis'] and not ada:
        b.append(f'penulis pertama di basis data: {c["penulis"]}')
    return b


def catatan_tahun(b):
    if len(b) == 1 and b[0].startswith('tahun'):
        return '. Hanya tahunnya berbeda: bisa edisi lain atau tahun unggah daring. Cek halaman penerbit.'
    return ''


def periksa(ref):
    try:
        if ref['doi']:
            c = lewat_doi(ref['doi'])
            if c:
                b = beda(ref, c)
                if any(x.startswith('tahun') for x in b) and int(ref['tahun']) in tahun_lain(c['doi']):
                    b = [x for x in b if not x.startswith('tahun')]
                if c['ditarik']:
                    return 'DITARIK', 'Artikel ini sudah ditarik (retracted). ' + '; '.join(b), c
                if any(x.startswith('judul') for x in b):
                    return 'TIDAK COCOK', 'DOI mengarah ke karya lain; ' + '; '.join(b), c
                return ('TIDAK COCOK', '; '.join(b) + catatan_tahun(b), c) if b else ('COCOK', '', c)
        c = lewat_judul(ref)
    except LayananGagal as e:
        return 'BELUM DICEK', f'Layanan tidak bisa dihubungi ({e}). Ulangi nanti.', None
    awal = f'DOI tidak terdaftar di OpenAlex/Crossref; coba buka https://doi.org/{ref["doi"]}. ' if ref['doi'] else ''
    if not c:
        return 'TIDAK DITEMUKAN', awal + 'Cari manual di Garuda, Google Scholar, atau situs jurnal.', None
    if c['ditarik']:
        return 'DITARIK', awal + 'Artikel ini sudah ditarik (retracted).', c
    b = beda(ref, c)
    if awal or b:
        return 'TIDAK COCOK', awal + 'Yang paling mirip: ' + ('; '.join(b) or 'judul, tahun, penulis sama') + catatan_tahun(b), c
    if not c['doi']:
        return 'COCOK', '', c
    if re.search(r'\bISBN\b', ref['teks']):
        return 'COCOK', 'Judul buku cocok, tetapi rekamannya bisa karya lain berjudul sama. Jangan salin DOI tanpa membukanya.', c
    return 'COCOK', 'Tanpa DOI di daftar. Buka calon DOI ini dan pastikan terbitannya sama sebelum menyalin.', c


def main():
    p = argparse.ArgumentParser()
    p.add_argument('berkas')
    p.add_argument('--csv')
    a = p.parse_args()
    teks = open(a.berkas, encoding='utf-8-sig').read()
    refs = list(baca_bib(teks) if a.berkas.lower().endswith('.bib') else baca_teks(teks))
    if not refs:
        sys.exit('Tidak ada referensi yang terbaca.')
    if not jaringan_terbuka():
        print('JARINGAN DITUTUP: api.openalex.org dan api.crossref.org tidak bisa dijangkau.\n'
              f'{len(refs)} referensi terbaca, belum ada yang diperiksa. Ini bukan kesalahan daftar pustaka.')
        sys.exit(3)
    baris = []
    with ThreadPoolExecutor(4) as kolam:
        hasil = list(kolam.map(periksa, refs))
    # gangguan sesaat sering hilang; ulangi satu per satu, paling banyak 20
    for i in [i for i, h in enumerate(hasil) if h[0] == 'BELUM DICEK'][:20]:
        time.sleep(1)
        hasil[i] = periksa(refs[i])
    for n, (r, (s, ket, c)) in enumerate(zip(refs, hasil), 1):
        baris.append([n, s, r['teks'], ket, c['doi'] if c else '', c['sumber'] if c else '',
                      c['terbitan'] if c else ''])
    kepala = ['no', 'status', 'referensi', 'catatan', 'doi_basis_data', 'sumber', 'terbitan_basis_data']
    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows([kepala] + baris)
    hitung = {}
    for b in baris:
        hitung[b[1]] = hitung.get(b[1], 0) + 1
    print(f'{len(baris)} referensi: ' + ', '.join(f'{k} {v}' for k, v in hitung.items()) + '\n')
    for b in baris:
        print(f'[{b[0]}] {b[1]} | {b[2][:90]}\n    {b[3]} {("DOI: " + b[4]) if b[4] else ""} {("(" + b[5] + ")") if b[5] else ""}')


if __name__ == '__main__':
    main()
