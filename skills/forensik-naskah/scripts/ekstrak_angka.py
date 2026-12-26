#!/usr/bin/env python3
"""Ambil hasil uji statistik dari teks paper, lalu langsung periksa. Hanya butuh Python 3.9+.

Pakai:  python ekstrak_angka.py paper.txt [--keluar angka.csv]

Yang dikenali: t(28) = 2.20, p = .036; F(2, 57) = 4.50, p = 0.015; r(28) = .45, p < .05;
chi-square(1) atau chi2(1, N = 90) = 3.84, p = .05; z = 2.10, p = .036;
OR/RR/HR = 1.45 (95% CI 1.10-1.92), p = 0.01.
Yang ditulis dengan format lain, terutama di tabel, tetap harus disalin manual ke angka.csv.
"""
import argparse, collections, csv, re, sys, unicodedata
from periksa_angka import BEDA, periksa

ANGKA = r'[-−–]?\s?\d*[.,]?\d+'
P = rf'[,;]?\s*(?:and\s+)?(?:two-tailed\s+|two-sided\s+)?p(?:[- ]?values?)?\s*(?P<tanda>[=<>≤≥])\s*(?P<p>\d?[.,]\d+(?:\s?[x×]\s?10\s?[-−–]\s?\d+)?)'
SELA = r'(?P<sela>[^.;()]{0,45}?)'
DF = r'\d+(?:,\d{3}(?!\d)|[.,]\d+)?'
POLA = [
    ('t', rf'(?<![\w²]) ?t\s*[\(\[]\s*(?:df\s*=\s*)?(?P<df1>{DF})\s*[\)\]]\s*=\s*(?P<x>{ANGKA}){SELA}{P}'),
    ('f', rf'(?<!\w)F\s*[\(\[]\s*(?P<df1>{DF})\s*[,;]\s*(?P<df2>{DF})\s*[\)\]]\s*=\s*(?P<x>{ANGKA}){SELA}{P}'),
    ('r', rf'(?<!\w)r\s*[\(\[]\s*(?P<df1>\d+)\s*[\)\]]\s*=\s*(?P<x>{ANGKA}){SELA}{P}'),
    ('chi2', rf'(?:[χΧ𝜒]\s*2?²?|chi-?squared?|[χx]\^?2)\s*[\(\[]\s*(?:df\s*=\s*)?(?P<df1>\d+)\s*(?:,\s*N\s*=\s*[\d,. ]+)?[\)\]]\s*=\s*(?P<x>{ANGKA}){SELA}{P}'),
    ('z', rf'(?<!\w)z\s*=\s*(?P<x>{ANGKA}){SELA}{P}'),
    ('rasio', rf'(?<!\w)(?:a?OR|a?HR|RR|odds ratio|hazard ratio|risk ratio|relative risk)\s*[=:,]?\s*(?P<x>\d+[.,]\d+)\s*[,;]?\s*[\(\[]?\s*'
              rf'95\s?%\s?(?:CI|confidence interval)\s*[=:,]?\s*[\(\[]?\s*(?P<lo>\d+[.,]\d+)\s*(?:[-−–—,;]|to)\s*(?P<hi>\d+[.,]\d+)\s*[\)\]]?(?:{P})?'),
]


def bersih(s):
    s = re.sub(r'\s', '', s).replace('−', '-').replace('–', '-').replace(',', '.')
    m = re.fullmatch(r'([\d.]+)[x×]10-(\d+)', s)
    if m:
        s = f'{float(m[1]) * 10 ** -int(m[2]):.12f}'.rstrip('0')
    return re.sub(r'^(-?)\.', r'\g<1>0.', s)


def ekstrak(teks):
    teks = re.sub(r'[\u2009\u202f\xa0\u200a\u2002\u2003]', ' ', unicodedata.normalize('NFC', teks))
    hasil = []
    for jenis, pola in POLA:
        for m in re.finditer(pola, teks, re.I if jenis in ('chi2', 'rasio') else 0):
            g = m.groupdict()
            # jangan ambil p milik uji lain yang berdekatan
            if re.search(r'[=<>]\s*[-−]?[\d.]+.*?\b[tFrz]\s*[\(=]', g.get('sela') or ''):
                continue
            b = {'jenis': jenis, 'lokasi': '...' + ' '.join(teks[max(0, m.start() - 45):m.end()].split()),
                 'nilai': bersih(g['x']), 'df1': bersih(g.get('df1') or ''), 'df2': bersih(re.sub(r',(?=\d{3}$)', '', g.get('df2') or '')),
                 'p': (g['tanda'] + ' ' + bersih(g['p'])).replace('= ', '') if g.get('p') else ''}
            if jenis == 'rasio':
                b.update(bawah=bersih(g['lo']), atas=bersih(g['hi']))
            hasil.append((m.start(), b))
    return [b for _, b in sorted(hasil, key=lambda h: h[0])]


def main():
    a = argparse.ArgumentParser()
    a.add_argument('paper')
    a.add_argument('--keluar', help='simpan sebagai angka.csv untuk dilengkapi manual')
    a = a.parse_args()
    hasil = ekstrak(open(a.paper, encoding='utf-8-sig').read())
    if not hasil:
        sys.exit('Tidak ada hasil uji berformat baku. Salin angkanya manual ke angka.csv.')
    if a.keluar:
        with open(a.keluar, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, ['jenis', 'lokasi', 'nilai', 'n', 'df1', 'df2', 'p', 'bawah', 'atas'], restval='')
            w.writeheader()
            w.writerows(hasil)
    cek = [(b, *periksa(b)) for b in hasil]
    hitung = collections.Counter(c[1] for c in cek)
    print(f'{len(cek)} hasil uji terbaca dari teks: ' + ', '.join(f'{k} {v}' for k, v in hitung.items()) + '\n')
    for b, s, ket in cek:
        if s == BEDA:
            print(f'{s} | {b["lokasi"]}\n    {ket}')


if __name__ == '__main__':
    main()
