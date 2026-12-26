#!/usr/bin/env python3
"""Periksa konsistensi angka yang dilaporkan dalam naskah. Hanya butuh Python 3.9+.

Pakai:  python periksa_angka.py angka.csv [--csv hasil.csv]
        python periksa_angka.py --data mentah.csv

angka.csv berkolom: jenis,lokasi,nilai,n,df1,df2,p,butir,catatan
  rerata  nilai=rerata seperti tertulis, n=jumlah orang, butir=jumlah butir skala (bawaan 1)
          Hanya untuk data bilangan bulat, misalnya skor Likert.
  persen  nilai=persentase seperti tertulis, n=penyebut
  t, r    nilai, df1, p
  z       nilai, p
  f       nilai, df1, df2, p
  chi2    nilai, df1, p
Kolom p ditulis seperti di naskah: 0,03 atau <0,001. Koma dan titik desimal diterima.
"""
import argparse, collections, csv, math, re, sys
from decimal import Decimal, InvalidOperation

OK, BEDA, LEWAT = 'KONSISTEN', 'TIDAK KONSISTEN', 'TIDAK BISA DIUJI'


def beta_reg(a, b, x):
    """Fungsi beta tak lengkap teregularisasi, pecahan berlanjut Lentz."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    if x > (a + 1) / (a + b + 2):
        return 1 - beta_reg(b, a, 1 - x)
    depan = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x)) / a
    kecil = 1e-300
    c, d = 1.0, 1 / (1 - (a + b) * x / (a + 1) or kecil)
    h = d
    for m in range(1, 5000):
        for k in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                  -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 / ((1 + k * d) or kecil)
            c = (1 + k / c) or kecil
            h *= c * d
        if abs(c * d - 1) < 1e-13:
            break
    return depan * h


def gamma_atas(a, x):
    """Q(a, x), ekor kanan distribusi gamma."""
    if x <= 0:
        return 1.0
    depan = math.exp(-x + a * math.log(x) - math.lgamma(a))
    if x < a + 1:
        suku = jumlah = 1 / a
        n = a
        while abs(suku) > abs(jumlah) * 1e-15:
            n += 1
            suku *= x / n
            jumlah += suku
        return max(0.0, 1 - depan * jumlah)
    b = x + 1 - a
    c, d = 1e300, 1 / b
    h = d
    for i in range(1, 5000):
        an = -i * (i - a)
        b += 2
        d = 1 / ((an * d + b) or 1e-300)
        c = (b + an / c) or 1e-300
        h *= c * d
        if abs(c * d - 1) < 1e-14:
            break
    return depan * h


def nilai_p(jenis, x, df1, df2):
    """Nilai p; dua arah untuk t, r, dan z."""
    x = abs(x)
    if jenis == 'z':
        return math.erfc(x / math.sqrt(2))
    if jenis == 'r':
        if x >= 1:
            return 0.0
        x = x * math.sqrt(df1 / (1 - x * x))
    if jenis in ('t', 'r'):
        return beta_reg(df1 / 2, 0.5, df1 / (df1 + x * x))
    if jenis == 'f':
        return beta_reg(df2 / 2, df1 / 2, df2 / (df2 + df1 * x))
    return gamma_atas(df1 / 2, x / 2)


def desimal(s):
    """Angka seperti tertulis. Titik ribuan tidak ditebak: tulis 1234, bukan 1.234."""
    return Decimal(s.strip().replace(',', '.').replace('−', '-').rstrip('%').strip())


def rentang(d):
    """Batas nilai asli sebelum dibulatkan, menerima semua cara pembulatan di titik tengah."""
    setengah = Decimal(1).scaleb(d.as_tuple().exponent) / 2
    return d - setengah, d + setengah


def bisa_dari_bulat(d, penyebut):
    """Adakah bilangan bulat k sehingga k/penyebut membulat ke d?"""
    bawah, atas = rentang(d)
    return math.ceil(bawah * penyebut) <= math.floor(atas * penyebut)


def uji_pecahan(b, persen):
    d, n = desimal(b['nilai']), int(desimal(b['n']))
    butir = int(desimal(b['butir'])) if b.get('butir') and not persen else 1
    if n < 1 or butir < 1:
        raise ValueError('n dan butir harus positif')
    langkah = Decimal(1).scaleb(d.as_tuple().exponent)
    if persen:
        d, langkah = d.scaleb(-2), langkah.scaleb(-2)
    penyebut = n * butir
    if langkah * penyebut >= 1:
        return LEWAT, f'n = {penyebut} terlalu besar untuk jumlah desimal ini; semua nilai mungkin.'
    if bisa_dari_bulat(d, penyebut):
        return OK, ''
    k = int(d * penyebut)
    dekat = [f'{(100 if persen else 1) * j / penyebut:.4g}' for j in (k, k + 1)]
    return BEDA, (f'Tidak ada {"jumlah orang" if persen else "jumlah skor bulat"} dengan penyebut {penyebut} '
                  f'yang menghasilkan nilai ini. Yang terdekat: {dekat[0]} atau {dekat[1]}.')


def uji_p(b):
    jenis = b['jenis']
    x = desimal(b['nilai'])
    df1 = float(desimal(b['df1'])) if jenis != 'z' else 0
    df2 = float(desimal(b['df2'])) if jenis == 'f' else 0
    if jenis != 'z' and df1 <= 0 or jenis == 'f' and df2 <= 0:
        raise ValueError('derajat bebas harus positif')
    if jenis == 'r' and abs(x) > 1 or jenis in ('f', 'chi2') and x < 0:
        return BEDA, f'Nilai {jenis} = {x} di luar rentang yang mungkin.'
    m = re.match(r'\s*([<>≤≥=]?)\s*(.+)', b['p'])
    tanda, p = m[1] or '=', desimal(m[2])
    if not 0 <= p <= 1:
        return BEDA, f'p = {p} di luar 0 sampai 1.'
    lo, hi = (abs(v) for v in rentang(x))
    if x and rentang(x)[0] * rentang(x)[1] < 0:
        lo = Decimal(0)
    lo, hi = sorted((lo, hi))
    if jenis == 'r':
        hi = min(hi, Decimal(1))
    # statistik lebih besar berarti p lebih kecil
    p_min, p_maks = nilai_p(jenis, float(hi), df1, df2), nilai_p(jenis, float(lo), df1, df2)
    if not x:
        p_maks = 1.0

    def cocok(a, z):
        if tanda in '<≤':
            return a <= float(p)
        if tanda in '>≥':
            return z >= float(p)
        bawah, atas = (float(v) for v in rentang(p))
        return a <= atas and z >= bawah
    if cocok(p_min, p_maks):
        return OK, ''
    hitung = nilai_p(jenis, float(x), df1, df2)
    ket = f'p hasil hitung ulang {"kurang dari 0.0001" if hitung < 0.0001 else f"{hitung:.4f}"}, di naskah {b["p"].strip()}.'
    if jenis in ('t', 'r', 'z') and cocok(p_min / 2, p_maks / 2):
        ket += ' Cocok bila ujinya satu arah; pastikan naskah menyebutkannya.'
    elif tanda == '=' and p == 0:
        ket += ' Tulis p < 0,001, bukan 0,000.' if hitung < 0.0005 else ''
    if tanda != '>' and (hitung < 0.05) != (float(p) < 0.05 or tanda in '<≤' and float(p) <= 0.05):
        ket += ' Kesimpulan signifikansi pada 0,05 ikut berubah.'
    return BEDA, ket


def periksa(b):
    b = {k: (v or '').strip() for k, v in b.items() if k}
    b['jenis'] = b.get('jenis', '').lower()
    try:
        if b['jenis'] in ('rerata', 'persen'):
            return uji_pecahan(b, b['jenis'] == 'persen')
        if b['jenis'] in ('t', 'r', 'z', 'f', 'chi2'):
            return uji_p(b)
        return LEWAT, f'Jenis "{b["jenis"]}" tidak dikenal.'
    except (InvalidOperation, ValueError, KeyError, TypeError) as e:
        return LEWAT, f'Isian kurang atau salah ({e.__class__.__name__}).'


def baca_csv(nama):
    with open(nama, encoding='utf-8-sig', newline='') as f:
        contoh = f.read(4096)
        f.seek(0)
        return list(csv.DictReader(f, delimiter=';' if contoh.count(';') > contoh.count(',') else ','))


def periksa_data(baris):
    """Petunjuk awal pada data mentah: baris kembar dan kolom yang berhubungan persis."""
    kolom = [k for k in baris[0] if k]
    # kolom pengenal (semua nilainya berbeda dan bulat berurutan) diabaikan
    angka = {}
    for k in kolom:
        try:
            angka[k] = [float(desimal(b[k])) for b in baris]
        except (InvalidOperation, AttributeError):
            pass
    pengenal = {k for k, v in angka.items() if sorted(v) == [min(v) + i for i in range(len(v))]}
    pakai = [k for k in kolom if k not in pengenal and not re.fullmatch(r'(id|no|nomor|nama|kode)', k.strip(), re.I)]
    temuan = []
    kembar = collections.defaultdict(list)
    for i, b in enumerate(baris, 2):
        kembar[tuple((b[k] or '').strip() for k in pakai)].append(i)
    for nomor in kembar.values():
        if len(nomor) > 1 and len(pakai) >= 4:
            temuan.append(f'Baris {", ".join(map(str, nomor))} identik di {len(pakai)} kolom.')
    nama = [k for k in pakai if k in angka and len(set(angka[k])) > 5]
    for i, a in enumerate(nama):
        for z in nama[i + 1:]:
            selisih = {round(p - q, 9) for p, q in zip(angka[a], angka[z])}
            if len(selisih) == 1:
                s = selisih.pop()
                temuan.append(f'Kolom "{a}" dan "{z}" ' + ('sama persis.' if s == 0 else f'selalu berselisih {s:g}.'))
    return temuan


def main():
    p = argparse.ArgumentParser()
    p.add_argument('berkas', nargs='?')
    p.add_argument('--csv')
    p.add_argument('--data')
    a = p.parse_args()
    if not a.berkas and not a.data:
        p.error('beri berkas angka atau --data')
    if a.data:
        baris = baca_csv(a.data)
        if not baris:
            sys.exit('Data kosong.')
        temuan = periksa_data(baris)
        print(f'Data mentah: {len(baris)} baris, {len(temuan)} hal perlu dijelaskan.')
        print('\n'.join('- ' + t for t in temuan))
    if a.berkas:
        baris = baca_csv(a.berkas)
        if not baris:
            sys.exit('Tidak ada angka yang terbaca.')
        hasil = [(n, b, *periksa(b)) for n, b in enumerate(baris, 1)]
        hitung = collections.Counter(h[2] for h in hasil)
        print(f'{len(hasil)} angka: ' + ', '.join(f'{k} {v}' for k, v in hitung.items()) + '\n')
        for n, b, s, ket in hasil:
            print(f'[{n}] {s} | {b.get("lokasi") or "-"} | {b.get("jenis")} = {b.get("nilai")}' + (f'\n    {ket}' if ket else ''))
        if a.csv:
            with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
                w = csv.writer(f)
                w.writerow(['no', 'status', 'lokasi', 'jenis', 'nilai', 'n', 'p', 'keterangan'])
                w.writerows([n, s, b.get('lokasi'), b.get('jenis'), b.get('nilai'), b.get('n'), b.get('p'), k]
                            for n, b, s, k in hasil)


if __name__ == '__main__':
    main()
