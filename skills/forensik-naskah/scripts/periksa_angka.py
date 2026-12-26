#!/usr/bin/env python3
"""Periksa konsistensi angka yang dilaporkan dalam naskah. Hanya butuh Python 3.9+.

Pakai:  python periksa_angka.py angka.csv [--csv hasil.csv]
        python periksa_angka.py --data mentah.csv

angka.csv berkolom jenis, lokasi, nilai, ditambah kolom yang diperlukan jenisnya.
Kolom yang tidak dipakai boleh dikosongkan atau tidak ditulis.
  rerata  nilai=rerata seperti tertulis, n=jumlah orang, butir=jumlah butir skala (bawaan 1)
          Hanya untuk data bilangan bulat, misalnya skor Likert.
  persen  nilai=persentase seperti tertulis, n=penyebut
  t, r    nilai, df1, p
  z       nilai, p
  f       nilai, df1, df2, p
  chi2    nilai, df1, p
  sd      nilai=SD, rerata, n; min dan maks skala bila ada. Hanya untuk data bilangan bulat, butir tunggal
  t2      nilai=t dua kelompok bebas; m1, sd1, n1, m2, sd2, n2
  rasio   nilai=OR, RR, atau HR; bawah, atas (interval kepercayaan 95%); p bila ada
  selisih nilai=selisih rerata atau koefisien; bawah, atas (95%); p bila ada
  f1      nilai=F1; presisi, recall (semuanya dalam satuan yang sama; satu kelas, bukan rata-rata makro)
  akurasi nilai=akurasi; sensitivitas, spesifisitas, npos, nneg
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


def uji_sd(b):
    """SD data bulat: jumlah kuadratnya harus bulat, separitas dengan jumlah skor, dan muat di skala."""
    sd, m, n = desimal(b['nilai']), desimal(b['rerata']), int(desimal(b['n']))
    if n < 2 or sd < 0:
        raise ValueError('n minimal 2')
    kecil = int(desimal(b['min'])) if b.get('min') else None
    besar = int(desimal(b['maks'])) if b.get('maks') else None
    if kecil is not None and besar is not None and not kecil <= m <= besar:
        return BEDA, f'Rerata {m} di luar skala {kecil} sampai {besar}.'
    bm, am = rentang(m)
    bs, as_ = rentang(sd)
    bs = max(bs, Decimal(0))
    jumlah = range(math.ceil(bm * n), math.floor(am * n) + 1)
    if not jumlah:
        return BEDA, f'Reratanya sendiri ({m}) mustahil untuk n = {n}, jadi SD tidak bisa dinilai.'
    if len(jumlah) > 20000:
        return LEWAT, 'n terlalu besar untuk jumlah desimal ini.'
    sebab = ''
    for k in jumlah:
        # jumlah kuadrat terkecil: skor serata mungkin; terbesar: skor di kedua ujung skala
        d, r = divmod(k, n)
        q_min, q_maks = (n - r) * d * d + r * (d + 1) ** 2, None
        if kecil is not None and besar is not None and besar > kecil:
            atas, sisa = divmod(k - n * kecil, besar - kecil)
            if atas >= n:
                atas, sisa = n, 0
            q_maks = atas * besar ** 2 + (n - atas - (sisa > 0)) * kecil ** 2 + ((kecil + sisa) ** 2 if sisa else 0)
        # sebagian orang memakai pembagi n, sebagian n - 1
        for pembagi in (n - 1, n):
            tengah = Decimal(k) * k / n
            lo, hi = math.ceil(bs * bs * pembagi + tengah), math.floor(as_ * as_ * pembagi + tengah)
            if q_maks is not None and lo > q_maks:
                sebab = 'besar'
                continue
            if hi < q_min:
                sebab = sebab or 'kecil'
                continue
            lo, hi = max(lo, q_min), hi if q_maks is None else min(hi, q_maks)
            if lo <= hi and (hi > lo or (lo - k) % 2 == 0):
                return OK, ''
    if sebab == 'besar':
        maks = math.sqrt(float((m - kecil) * (besar - m)) * n / (n - 1))
        return BEDA, f'SD paling besar yang mungkin untuk rerata {m} pada skala {kecil} sampai {besar} sekitar {maks:.2f}.'
    if sebab == 'kecil':
        return BEDA, 'SD terlalu kecil untuk rerata pecahan dari skor bulat.'
    return BEDA, f'Tidak ada susunan {n} skor bulat yang menghasilkan rerata {m} dan SD {sd} sekaligus.'


def uji_t2(b):
    """t dari rerata, SD, dan n; menerima rumus Student maupun Welch."""
    m1, s1, m2, s2 = (desimal(b[k]) for k in ('m1', 'sd1', 'm2', 'sd2'))
    n1, n2 = int(desimal(b['n1'])), int(desimal(b['n2']))
    t = desimal(b['nilai'])
    if min(n1, n2) < 2 or min(s1, s2) < 0:
        raise ValueError('n minimal 2 dan SD tidak negatif')
    r = [[float(v) for v in rentang(x)] for x in (m1, s1, m2, s2)]
    beda = [r[0][0] - r[2][1], r[0][1] - r[2][0]]
    lo_d = 0 if beda[0] <= 0 <= beda[1] else min(map(abs, beda))
    hi_d = max(map(abs, beda))

    def galat(a, c, gabung):
        if gabung:
            return math.sqrt(((n1 - 1) * a * a + (n2 - 1) * c * c) / (n1 + n2 - 2) * (1 / n1 + 1 / n2))
        return math.sqrt(a * a / n1 + c * c / n2)
    lo_t, hi_t = (float(abs(v)) for v in sorted(rentang(abs(t))))
    if abs(t) < abs(rentang(t)[0] - t):
        lo_t = 0
    hitung = []
    for gabung in (True, False):
        g_lo, g_hi = galat(max(r[1][0], 0), max(r[3][0], 0), gabung), galat(r[1][1], r[3][1], gabung)
        if lo_d / g_hi <= hi_t and (hi_d / g_lo if g_lo else math.inf) >= lo_t:
            return OK, ''
        g0 = galat(float(s1), float(s2), gabung)
        hitung.append(f'{abs(float(m1 - m2)) / g0:.2f}' if g0 else 'tak hingga')
    ket = f't hasil hitung ulang {hitung[0]} (Student) atau {hitung[1]} (Welch), di naskah {abs(t)}.'
    # SE yang tertulis sebagai SD adalah kekeliruan yang umum
    se = abs(float(m1 - m2)) / (math.hypot(float(s1), float(s2)) or 1)
    if lo_t * .97 <= se <= hi_t * 1.03:
        ket += ' Cocok bila yang tertulis sebagai SD sebenarnya galat baku (SE).'
    return BEDA, ket


def uji_interval(b, rasio):
    """Titik taksiran harus di tengah interval 95%, dan p harus sejalan dengan intervalnya."""
    x, lo, hi = (desimal(b[k]) for k in ('nilai', 'bawah', 'atas'))
    if lo > hi:
        return BEDA, 'Batas bawah lebih besar daripada batas atas.'
    if not lo <= x <= hi:
        return BEDA, f'Nilai {x} berada di luar intervalnya sendiri.'
    if rasio and lo <= 0:
        return (BEDA, 'Rasio tidak mungkin berbatas nol atau negatif.') if lo < 0 else (LEWAT, 'Batas bawah 0 karena pembulatan.')

    def f(v):
        return math.log(max(float(v), 1e-9)) if rasio else float(v)
    bx, bl, bh = ([f(v) for v in rentang(d)] for d in (x, lo, hi))
    if hi == lo:
        return LEWAT, 'Interval terlalu sempit setelah dibulatkan.'
    # toleransi 5% lebar interval, karena sebagian metode tidak persis simetris
    longgar = 0.05 * (f(hi) - f(lo))
    tengah = (bl[0] + bh[0]) / 2 - longgar, (bl[1] + bh[1]) / 2 + longgar
    if tengah[0] > bx[1] or tengah[1] < bx[0]:
        t = (f(lo) + f(hi)) / 2
        return BEDA, (f'Titik tengah interval {math.exp(t) if rasio else t:.3g}, sedangkan nilai tertulis {x}. '
                      'Wajar bila intervalnya dihitung dengan bootstrap, eksak, atau profil.')
    if b.get('p'):
        m = re.match(r'\s*([<>≤≥=]?)\s*(.+)', b['p'])
        tanda, p = m[1] or '=', desimal(m[2])
        nol = lo <= (1 if rasio else 0) <= hi
        di_tepi = any(rentang(v)[0] <= (1 if rasio else 0) <= rentang(v)[1] for v in (lo, hi))
        signifikan = p <= Decimal('0.05') if tanda in '<≤' else p < Decimal('0.05') if tanda == '=' else False
        tahu = tanda == '=' or signifikan or tanda in '>≥' and p >= Decimal('0.05')
        if tahu and not di_tepi and signifikan == nol and abs(p - Decimal('0.05')) > Decimal('0.01'):
            return BEDA, (f'Interval 95% {"memuat" if nol else "tidak memuat"} {1 if rasio else 0}, '
                          f'tetapi p {b["p"].strip()}. Keduanya tidak sejalan bila berasal dari uji yang sama.')
    return OK, ''


def pecahan(b, *nama):
    """Baca metrik; 0-1 atau persen dikenali dari besarnya dan harus seragam."""
    d = [desimal(b[k]) for k in nama]
    skala = 100 if max(d) > 1 else 1
    if max(d) > skala or min(d) < 0:
        raise ValueError('metrik di luar rentang')
    return [[float(v) / skala for v in rentang(x)] for x in d], skala


def uji_f1(b):
    (f, p, r), skala = pecahan(b, 'nilai', 'presisi', 'recall')

    def hitung(a, c):
        return 2 * a * c / (a + c) if a + c > 0 else 0
    lo, hi = hitung(max(p[0], 0), max(r[0], 0)), hitung(p[1], r[1])
    if lo <= f[1] and hi >= f[0]:
        return OK, ''
    return BEDA, (f'F1 hasil hitung ulang {hitung(sum(p) / 2, sum(r) / 2) * skala:.4g}. '
                  'Wajar bila angkanya rata-rata makro antarkelas atau antarlipatan.')


def uji_akurasi(b):
    (a, se, sp), skala = pecahan(b, 'nilai', 'sensitivitas', 'spesifisitas')
    pos, neg = int(desimal(b['npos'])), int(desimal(b['nneg']))
    if min(pos, neg) < 1:
        raise ValueError('npos dan nneg harus positif')
    lo, hi = ((se[i] * pos + sp[i] * neg) / (pos + neg) for i in (0, 1))
    if lo <= a[1] and hi >= a[0]:
        return OK, ''
    return BEDA, (f'Akurasi hasil hitung ulang {(lo + hi) / 2 * skala:.4g} untuk {pos} positif dan {neg} negatif. '
                  'Wajar bila angkanya rata-rata antarlipatan.')


UJI_LAIN = {'sd': uji_sd, 't2': uji_t2, 'rasio': lambda b: uji_interval(b, True),
            'selisih': lambda b: uji_interval(b, False), 'f1': uji_f1, 'akurasi': uji_akurasi}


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
        if b['jenis'] in UJI_LAIN:
            return UJI_LAIN[b['jenis']](b)
        return LEWAT, f'Jenis "{b["jenis"]}" tidak dikenal.'
    except (InvalidOperation, ValueError, KeyError, TypeError, OverflowError) as e:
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
    n = len(baris)
    for k in nama:
        teks = [(b[k] or '').strip().replace(',', '.') for b in baris]
        # blok nilai berurutan yang muncul lagi di kolom yang sama
        letak = {}
        if len(set(teks)) >= max(8, n // 8):
            for i in range(n - 5):
                blok = tuple(teks[i:i + 6])
                if blok in letak and i - letak[blok] >= 6 and len(set(blok)) >= 4:
                    temuan.append(f'Kolom "{k}": enam nilai berurutan di baris {letak[blok] + 2} sampai {letak[blok] + 7} '
                                  f'terulang persis mulai baris {i + 2}.')
                    break
                letak.setdefault(blok, i)
        # angka terakhir hasil pengukuran biasanya tersebar merata
        akhir = [t[-1] for t in teks if re.fullmatch(r'-?\d+(\.\d+)?', t) and len(re.sub(r'\D', '', t)) >= 3]
        desimal_sama = len({len(t.partition('.')[2]) for t in teks}) == 1
        if len(akhir) >= 100 and desimal_sama and len(set(teks)) >= 50:
            hitung = collections.Counter(akhir)
            chi = sum((hitung[str(d)] - len(akhir) / 10) ** 2 / (len(akhir) / 10) for d in range(10))
            if nilai_p('chi2', chi, 9, 0) < 0.0001:
                sering = ', '.join(f'{d} ({c} kali)' for d, c in hitung.most_common(2))
                temuan.append(f'Kolom "{k}": angka terakhir tidak tersebar merata; paling sering {sering} dari {len(akhir)} nilai. '
                              'Wajar bila alat ukur atau pencatat membulatkan.')
    # orang yang menjawab sama di semua butir skala
    butir = [k for k in pakai if k in angka and set(angka[k]) <= set(range(0, 11)) and 3 <= len(set(angka[k])) <= 11]
    if len(butir) >= 8:
        lurus = sum(len({angka[k][i] for k in butir}) == 1 for i in range(n))
        if lurus > max(2, 0.05 * n):
            temuan.append(f'{lurus} dari {n} responden menjawab sama persis di {len(butir)} kolom berskala.')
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
