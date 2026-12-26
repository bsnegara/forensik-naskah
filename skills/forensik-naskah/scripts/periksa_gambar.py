#!/usr/bin/env python3
"""Periksa gambar dalam naskah: jejak pembuat AI, gambar ganda, dan area yang disalin.

Pakai:  python periksa_gambar.py naskah.docx|paper.pdf|folder|gambar.png ... [--bantu folder] [--csv hasil.csv]

Memerlukan Pillow dan numpy. Berkas PDF memerlukan pdfimages (poppler) atau PyMuPDF.
--bantu menyimpan versi kontras tinggi setiap gambar untuk diperiksa mata.
"""
import argparse, collections, csv, io, os, re, shutil, subprocess, sys, tempfile, zipfile
from itertools import combinations
import numpy as np
from PIL import Image, ImageFilter, ImageOps

AKHIRAN = ('.png', '.jpg', '.jpeg', '.tif', '.tiff', '.webp', '.bmp', '.gif')
PEMBUAT_AI = re.compile(rb'midjourney|dall[\xc2\xb7.\-\s]{0,3}e\b|stable[ _-]?diffusion|adobe firefly|comfyui|automatic1111|'
                        rb'novelai|leonardo\.ai|ideogram\.ai|openai|gpt-?4o|gpt-image|google imagen|made with google ai|'
                        rb'flux\.1|dreamstudio|bing image creator', re.I)
PENYUNTING = re.compile(rb'adobe photoshop[^\x00<"]{0,20}|\bgimp\b[^\x00<"]{0,10}|snapseed|picsart|canva|affinity photo', re.I)
AREA = 48        # luas terkecil area salinan, dalam kotak 8 x 8 piksel
SISI = 1000      # sisi terpanjang saat mencari area salinan


def kumpulkan(jalur):
    """(nama, isi berkas) untuk setiap gambar; salinan byte-identik tetap dihitung terpisah."""
    for j in jalur:
        kecil = j.lower()
        if os.path.isdir(j):
            for akar, _, berkas in sorted(os.walk(j)):
                for b in sorted(berkas):
                    if b.lower().endswith(AKHIRAN):
                        yield os.path.relpath(os.path.join(akar, b), j), open(os.path.join(akar, b), 'rb').read()
        elif kecil.endswith(('.docx', '.pptx', '.odt')):
            with zipfile.ZipFile(j) as z:
                for n in sorted(z.namelist()):
                    if n.lower().endswith(AKHIRAN):
                        yield os.path.basename(n), z.read(n)
        elif kecil.endswith('.pdf'):
            yield from dari_pdf(j)
        elif kecil.endswith(AKHIRAN):
            yield os.path.basename(j), open(j, 'rb').read()
        else:
            print(f'Dilewati, jenis berkas tidak dikenal: {j}', file=sys.stderr)


def dari_pdf(j):
    if shutil.which('pdfimages'):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['pdfimages', '-all', '-p', j, os.path.join(d, 'hal')], check=True)
            for b in sorted(os.listdir(d)):
                if b.lower().endswith(AKHIRAN):
                    yield b, open(os.path.join(d, b), 'rb').read()
        return
    try:
        import fitz
    except ImportError:
        sys.exit('Untuk PDF, pasang poppler (pdfimages) atau PyMuPDF, atau simpan gambarnya ke satu folder.')
    dok = fitz.open(j)
    lihat = set()
    for hal in dok:
        for g in hal.get_images():
            if g[0] not in lihat:
                lihat.add(g[0])
                x = dok.extract_image(g[0])
                yield f'hal-{hal.number + 1:03d}-{g[0]}.{x["ext"]}', x['image']


def jejak(isi, g):
    """Petunjuk asal gambar dari metadata. Tanpa jejak bukan berarti asli."""
    t = []
    meta = b' '.join(str(v).encode('utf-8', 'ignore')[:4000] for v in g.info.values() if isinstance(v, (str, bytes)))
    try:
        meta += b' ' + b' '.join(str(v).encode('utf-8', 'ignore') for v in g.getexif().values())
    except Exception:
        pass
    xmp = b' '.join(re.findall(rb'<x:xmpmeta.*?</x:xmpmeta>', isi, re.S))
    c2pa = b'jumb' in isi and b'c2pa' in isi
    # manifes C2PA memuat nama pembuat di dalam kotak JUMBF, jadi seluruh berkas dibaca bila ada
    sumber = meta + b' ' + xmp + (b' ' + isi if c2pa else b'')
    if re.search(rb'(?<!composite)(?<!compositeWith)trainedAlgorithmicMedia', sumber, re.I):
        t.append(('JEJAK AI', 'Metadata menyatakan gambar dibuat oleh model AI (trainedAlgorithmicMedia).'))
    elif re.search(rb'compositeWithTrainedAlgorithmicMedia', sumber, re.I):
        t.append(('JEJAK AI', 'Metadata menyatakan sebagian gambar dibuat atau disunting model AI.'))
    m = PEMBUAT_AI.search(sumber)
    if m:
        t.append(('JEJAK AI', f'Metadata menyebut "{m[0].decode("utf-8", "ignore")}".'))
    if 'parameters' in g.info and 'Steps:' in str(g.info['parameters']) or 'workflow' in g.info and 'prompt' in g.info:
        t.append(('JEJAK AI', 'Berkas PNG menyimpan perintah (prompt) pembuat gambar AI.'))
    if c2pa and not t:
        t.append(('INFO ASAL', 'Ada kredensial konten C2PA. Buka contentcredentials.org/verify untuk membacanya.'))
    m = PENYUNTING.search(sumber)
    if m:
        t.append(('INFO SUNTING', f'Pernah disimpan dengan {m[0].decode("utf-8", "ignore").strip()}. Lazim, bukan bukti manipulasi.'))
    return t


def abu(g):
    if g.mode in ('RGBA', 'LA', 'P'):
        g = g.convert('RGBA')
        g = Image.alpha_composite(Image.new('RGBA', g.size, 'white'), g)
    return g.convert('L')


def pangkas(a):
    """Buang tepi polos."""
    beda = np.abs(a.astype(int) - int(a[0, 0])) > 12
    b, k = np.where(beda.any(1))[0], np.where(beda.any(0))[0]
    return a[b[0]:b[-1] + 1, k[0]:k[-1] + 1] if len(b) and len(k) else a


def sidik(a, n=48):
    x = np.asarray(Image.fromarray(a).resize((n, n), Image.BILINEAR), float)
    x -= x.mean()
    s = np.linalg.norm(x)
    return x / s if s > 1 else None


def orientasi(x):
    for cermin, y in (('', x), ('dicerminkan', x[:, ::-1])):
        for p in range(4):
            yield ' dan '.join(filter(None, (cermin, f'diputar {90 * p} derajat' if p else ''))), np.rot90(y, p)


def ganda(data):
    t = []
    for (n1, a1, s1), (n2, a2, s2) in combinations(data, 2):
        if s1 is None or s2 is None:
            continue
        terbaik = max(((float((s1 * y).sum()), nama, k) for k, (nama, y) in enumerate(orientasi(s2))), key=lambda v: v[0])
        if terbaik[0] < 0.97:
            continue
        # pastikan pada ukuran lebih besar supaya grafik yang hanya mirip tidak ikut
        x, y = sidik(a1, 96), sidik(a2, 96)
        y = list(orientasi(y))[terbaik[2]][1]
        halus = float((x * y).sum())
        if halus >= 0.96:
            t.append(('GAMBAR GANDA', f'{n1} dan {n2}', 'Hampir identik' + (f' setelah {terbaik[1]}' if terbaik[1] else '')
                      + f' (kemiripan {halus:.3f}).'))
    return t


def titik_khas(a, paling=1500):
    """Titik yang menonjol (mengikuti isi gambar, bukan kisi) dan pola 16 x 16 piksel di sekitarnya."""
    if min(a.shape) < 64:
        return np.empty((0, 2), int), np.empty((0, 256), np.float32), a
    g = Image.fromarray(a)
    halus = np.asarray(g.filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    beda = halus - np.asarray(g.filter(ImageFilter.GaussianBlur(2.5)), np.float32)
    # puncak dan lembah lokal dalam jendela 5 x 5
    kuat = np.abs(beda)
    jendela = np.lib.stride_tricks.sliding_window_view(np.pad(kuat, 2), (5, 5)).max((2, 3))
    kuat = np.where((kuat == jendela) & (kuat > 2), kuat, 0)
    kuat[:8], kuat[-8:], kuat[:, :8], kuat[:, -8:] = 0, 0, 0, 0
    pos = np.argwhere(kuat > 0)
    pos = pos[np.argsort(-kuat[pos[:, 0], pos[:, 1]], kind='stable')]
    # sebar merata: paling banyak 6 titik per petak 40 x 40 supaya teks tebal tidak menghabiskan jatah
    isi, pilih = collections.Counter(), []
    for y, x in pos:
        k = (y // 40, x // 40)
        if isi[k] < 6:
            isi[k] += 1
            pilih.append((y, x))
            if len(pilih) == paling:
                break
    pos = np.array(pilih, int).reshape(-1, 2)
    if not len(pos):
        return pos, np.empty((0, 256), np.float32), a
    w = np.lib.stride_tricks.sliding_window_view(halus, (16, 16))
    f = w[pos[:, 0] - 8, pos[:, 1] - 8].reshape(len(pos), -1).copy()
    f -= f.mean(1, keepdims=True)
    f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-6
    return pos, f, a


def salinan(nama1, b1, nama2=None, b2=None):
    """Cari area yang sama persis dengan pergeseran tetap, di satu gambar atau antara dua gambar."""
    satu = b2 is None
    p1, f1, a1 = b1
    p2, f2, a2 = b1 if satu else b2
    if len(p1) < 8 or len(p2) < 8:
        return []
    mirip = f1 @ f2.T
    if satu:  # abaikan titik itu sendiri dan tetangganya
        jauh = np.abs(p1[:, None] - p1[None]).max(2)
        mirip[jauh < 32] = -1
    suara = collections.Counter()
    terdekat = np.argpartition(-mirip, 3, axis=1)[:, :3]
    for i, js in enumerate(terdekat):
        for q in js[mirip[i, js] > 0.95]:
            d = (int(p2[q][0] - p1[i][0]), int(p2[q][1] - p1[i][1]))
            if not satu or d > (0, 0):
                # titik bisa bergeser satu piksel karena kompresi
                for v in range(-1, 2):
                    for h in range(-1, 2):
                        suara[d[0] + v, d[1] + h] += 2 if v == h == 0 else 1
    calon = []
    for d, n in suara.most_common(300):
        if n < 6 or len(calon) == 10:
            break
        if all(max(abs(d[0] - c[0]), abs(d[1] - c[1])) > 2 for c in calon):
            calon.append(d)
    hasil = []
    for d in calon:
        # bandingkan langsung kedua area pada pergeseran itu
        y0, y1 = max(0, -d[0]), min(a1.shape[0], a2.shape[0] - d[0])
        x0, x1 = max(0, -d[1]), min(a1.shape[1], a2.shape[1] - d[1])
        if y1 - y0 < 32 or x1 - x0 < 32:
            continue
        u, v = a1[y0:y1, x0:x1].astype(np.float32), a2[y0 + d[0]:y1 + d[0], x0 + d[1]:x1 + d[1]].astype(np.float32)
        h, l = (y1 - y0) // 8 * 8, (x1 - x0) // 8 * 8

        def kotak(z):
            return z[:h, :l].reshape(h // 8, 8, l // 8, 8).mean((1, 3))
        mu, mv = kotak(u), kotak(v)
        su = np.sqrt(np.maximum(kotak(u * u) - mu ** 2, 0))
        sv = np.sqrt(np.maximum(kotak(v * v) - mv ** 2, 0))
        kov = kotak(u * v) - mu * mv
        sama = (su > 3) & (sv > 3) & (kov > 0.88 * su * sv)
        luas, kotak_ = terbesar(sama)
        # cukup luas, padat, dan bukan sekadar garis atau pola yang berulang
        if luas >= AREA and min(kotak_[2] - kotak_[0], kotak_[3] - kotak_[1]) >= 6 \
                and luas >= 0.55 * (kotak_[2] - kotak_[0]) * (kotak_[3] - kotak_[1]) \
                and (not satu or abs(d[0]) >= (kotak_[2] - kotak_[0]) * 8 or abs(d[1]) >= (kotak_[3] - kotak_[1]) * 8) \
                and khas(a1, y0 + kotak_[0] * 8, x0 + kotak_[1] * 8, (kotak_[2] - kotak_[0]) * 8, (kotak_[3] - kotak_[1]) * 8):
            y, x = y0 + kotak_[0] * 8, x0 + kotak_[1] * 8
            tt, ll = (kotak_[2] - kotak_[0]) * 8, (kotak_[3] - kotak_[1]) * 8
            hasil.append(('AREA SAMA', nama1 if satu else f'{nama1} dan {nama2}',
                          f'Area sekitar {ll} x {tt} piksel di (x {x}, y {y}) sama dengan di (x {x + d[1]}, y {y + d[0]})'
                          + ('.' if satu else ' pada gambar kedua.') + f' Koordinat pada gambar dengan sisi terpanjang {SISI}.'))
            break
    return hasil


def khas(a, y, x, t, l):
    """Benar bila area itu berisi tekstur foto dan tidak mirip dirinya sendiri saat digeser sedikit."""
    r = a[y:y + t, x:x + l].astype(np.float32)
    # garis, tabel, dan teks: sebagian besar piksel satu warna latar
    if (np.abs(r - np.bincount(r.astype(int).ravel()).argmax()) < 4).mean() > 0.3:
        return False
    for dy, dx in ((0, 12), (12, 0), (0, 24), (24, 0), (12, 12), (12, -12)):
        u = r[dy:, max(dx, 0):l + min(dx, 0)]
        v = r[:t - dy, max(-dx, 0):l - max(dx, 0)]
        if np.corrcoef(u.ravel(), v.ravel())[0, 1] > 0.85:
            return False
    return True


def terbesar(m):
    """Luas dan kotak batas kelompok terhubung terbesar."""
    lihat, juara = np.zeros_like(m), (0, (0, 0, 0, 0))
    for y, x in zip(*np.where(m)):
        if lihat[y, x]:
            continue
        lihat[y, x], tumpuk, titik = True, [(y, x)], []
        while tumpuk:
            b, k = tumpuk.pop()
            titik.append((b, k))
            for c, e in ((b + 1, k), (b - 1, k), (b, k + 1), (b, k - 1)):
                if 0 <= c < m.shape[0] and 0 <= e < m.shape[1] and m[c, e] and not lihat[c, e]:
                    lihat[c, e] = True
                    tumpuk.append((c, e))
        if len(titik) > juara[0]:
            z = np.array(titik)
            juara = len(titik), (*z.min(0), *(z.max(0) + 1))
    return juara


def kecilkan(g):
    g = g.copy()
    g.thumbnail((SISI, SISI), Image.LANCZOS)
    return np.asarray(g)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('berkas', nargs='+')
    p.add_argument('--bantu')
    p.add_argument('--csv')
    a = p.parse_args()
    temuan, data, blok, gagal = [], [], [], []
    for nama, isi in kumpulkan(a.berkas):
        try:
            g = Image.open(io.BytesIO(isi))
            temuan += [(s, nama, k) for s, k in jejak(isi, g)]
            g = abu(ImageOps.exif_transpose(g))
        except Exception as e:
            gagal.append(f'{nama} ({e.__class__.__name__})')
            continue
        if min(g.size) < 100:
            continue  # ikon dan logo
        x = pangkas(np.asarray(g))
        data.append((nama, x, sidik(x) if min(x.shape) >= 60 else None))
        blok.append((nama, titik_khas(kecilkan(g))))
        if a.bantu:
            os.makedirs(a.bantu, exist_ok=True)
            ImageOps.equalize(g).save(os.path.join(a.bantu, re.sub(r'\W+', '_', nama) + '.png'))
    if not data and not temuan:
        sys.exit('Tidak ada gambar yang bisa diperiksa.' + (f' Gagal dibuka: {", ".join(gagal)}' if gagal else ''))
    kembar = ganda(data)
    temuan += kembar
    pasangan = {t[1] for t in kembar}
    for n, b in blok:
        temuan += salinan(n, b)
    # antar gambar: hanya bila jumlahnya wajar, karena waktunya naik kuadratik
    antar = len(blok) <= 40
    if antar:
        for (n1, b1), (n2, b2) in combinations(blok, 2):
            if f'{n1} dan {n2}' not in pasangan:
                temuan += salinan(n1, b1, n2, b2)
    hitung = collections.Counter(t[0] for t in temuan)
    print(f'{len(data)} gambar diperiksa. ' + (', '.join(f'{k} {v}' for k, v in hitung.items()) or 'Tidak ada temuan') + '.\n')
    for s, n, k in temuan:
        print(f'{s} | {n}\n    {k}')
    if gagal:
        print('Tidak bisa dibuka: ' + ', '.join(gagal))
    if not antar:
        print(f'Area yang sama antar gambar tidak diperiksa karena ada {len(blok)} gambar; periksa per bagian, paling banyak 40.')
    print('\nTanpa jejak AI bukan berarti gambarnya asli: metadata hilang saat gambar disimpan ulang, ditangkap layar, '
          'atau dimasukkan ke PDF.')
    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows([('temuan', 'gambar', 'keterangan')] + temuan)


if __name__ == '__main__':
    main()
