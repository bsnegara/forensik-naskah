#!/usr/bin/env python3
"""Cari sinyal yang sering menyertai paper mill dalam teks paper. Hanya butuh Python 3.9+, tanpa internet.

Pakai:  python periksa_papermill.py paper.txt [paper-lain.txt ...] [--csv hasil.csv]

Satu berkas: frasa janggal hasil parafrase mesin, sisa keluaran chatbot, dan nama lini sel yang tidak terverifikasi.
Dua berkas atau lebih: juga teks dan deret angka yang sama antar paper. Ini sinyal yang paling kuat.
Sinyal bukan bukti. Rujukan yang ditarik diperiksa dengan periksa_terbitan.py.
"""
import argparse, collections, csv, os, re, sys

# frasa janggal = istilah baku yang mungkin dimaksud; sebagian dari Cabanac dkk. (2021), arXiv:2107.06751
FRASA = r'''
(counterfeit|man-?made|human-made|fake) (consciousness|brainpower|awareness) = artificial intelligence
computerized reasoning = artificial intelligence
profound (learning|neural) = deep learning
(counterfeit|fake|man-?made|profound|convolutional|repetitive|intermittent) neural (organi[sz]ation|system) = neural network
(enormous|colossal|immense|tremendous) information = big data
information (stockroom|distribution cent(er|re)) = data warehouse
(haze|mist|cloud) figuring = fog atau cloud computing
elite figuring = high performance computing
(designs|illustrations) (preparing|handling) unit = graphics processing unit
focal (preparing|handling) unit = central processing unit
(facial|face|discourse|voice|picture|example) acknowledge?ment = recognition
(irregular|arbitrary) (woodland|timberland|backwoods|forest) = random forest
(help|bolster|backing) vector (machine|relapse) = support vector machine
(credulous|gullible|innocent|guileless) bayes = naive Bayes
k-?closest neighbou?rs? = k-nearest neighbor
(straight|strategic) relapse = regression
hereditary calculation = genetic algorithm
molecule swarm = particle swarm
subterranean insect (state|province|settlement|colony) = ant colony
fluffy (rationale|logic|set|hypothesis) = fuzzy logic
mean[- ]squared? (mistake|blunder) = mean square error
mean (outright|supreme) (mistake|blunder|error) = mean absolute error
(signal|flag|sign|motion|indicator)[- ]to[- ](clamou?r|commotion) = signal to noise
(highlight|include) (extraction|determination) = feature extraction atau selection
picture (handling|preparing) = image processing
fortification learning = reinforcement learning
irregular access = random access
(leftover|lingering|motor) vitality = residual atau kinetic energy
work process motor = workflow engine
bosom (malignancy|malignant growth|disease|peril|cancer|tumou?r) = breast cancer
cellular breakdown in the lungs? = lung cancer
(kidney|renal|heart|cardiovascular|liver) disappointment = organ failure
(insusceptible|invulnerable) (framework|reaction) = immune system atau response
(free|unrestricted) (revolutionaries|extremists) = free radicals
oxygen (animal categories|animal types) = oxygen species
quality articulation = gene expression
(medication|drug|medicate) conveyance = drug delivery
attractive (reverberation|field|nanoparticles?) = magnetic
(figured|registered|processed) tomography = computed tomography
x-?(beam|bar) (diffraction|imaging|picture) = X-ray
focal sensory system = central nervous system
(parkinson|alzheimer)['’]?s? (infection|ailment) = disease
lactose bigotry = lactose intolerance
warm (move|exchange) = heat transfer
warm conductivity = thermal conductivity
limited component (technique|strategy|investigation|examination) = finite element
surface (unpleasantness|harshness) = surface roughness
(sun oriented|sunlight based|sun based) (energy|vitality|cell|board|power)s? = solar
'''
AI = r'''as an ai (language )?model|as a large language model|regenerate response|(my|of my) (last )?(knowledge (update|cutoff)|training data)
|i (don['’]t|do not|cannot|can['’]t) (have access to|browse) (real-?time|the internet)|(certainly|sure|of course)[,!] here(['’]s| is| are)
|sebagai model bahasa|sebagai (sebuah )?(asisten|model) ai|berikut (adalah )?versi (yang )?(sudah )?diperbaiki'''.replace('\n', '')
# identitas yang asalnya tidak dapat ditelusuri menurut studi 2024, https://pubmed.ncbi.nlm.nih.gov/38751110/
LINI = r'\b(BGC-?803|BSG-?803|BSG-?823|GSE-1|HGC-?7901|HGC-?803|MGC-?823)\b(?= (?:cell|line|and|or|,))'
BAKU = (r'conflicts? of interest|competing interest|commercial or financial|publisher.{0,3}s note|usepackage|creative commons|open access|svg|conceal|anonymity'
        r'|informed consent|helsinki|ethics committee|review board|supplementary material|corresponding author|affiliated organi'
        r'|authors? contribut|approved the|konflik kepentingan|komisi etik|persetujuan etik')
KATA, MINIMAL = 12, 30    # panjang potongan teks, jumlah potongan sama yang dilaporkan
DERET = 6                 # angka desimal berurutan yang sama
POLA = [(re.compile(r'\b(?:' + a.strip().replace(' ', r'[\s-]+').replace('[-[\\s-]+]', r'[\s-]') + r')\b', re.I), b.strip())
        for a, b in (x.rsplit(' = ', 1) for x in FRASA.strip().splitlines())]


def badan(t):
    """Teks tanpa daftar pustaka, supaya judul yang dikutip tidak ikut dihitung."""
    m = [x.start() for x in re.finditer(r'^\W*(\d+\.?\s*)?(references|bibliography|daftar pustaka|referensi)\W*$', t, re.I | re.M)]
    return t[:m[-1]] if m and m[-1] > len(t) * 0.3 else t


def kutip(t, m, lebar=60):
    return '...' + re.sub(r'\s+', ' ', t[max(0, m.start() - lebar):m.end() + lebar]).strip() + '...'


def satu(t):
    hasil = []
    for pola, baku in POLA:
        m = list(pola.finditer(t))
        if m:
            hasil.append(('FRASA JANGGAL', f'"{re.sub(chr(10), " ", m[0][0])}" {len(m)} kali; istilah bakunya mungkin {baku}. {kutip(t, m[0])}'))
    m = re.search(AI, t, re.I)
    if m:
        hasil.append(('SISA CHATBOT', kutip(t, m)))
    n = collections.Counter(x[0] for x in re.finditer(LINI, t))
    if n:
        hasil.append(('LINI SEL', f'{", ".join(n)}: asalnya tidak dapat ditelusuri. Minta sumber dan hasil autentikasi STR.'))
    return hasil


def potongan(t):
    """Potongan 12 kata per kalimat; pernyataan baku penerbit dan etik dilewati."""
    hasil = set()
    for kalimat in re.split(r'(?<=[a-z\d)\]][.;:?!])\s+(?=[A-Z])', t):
        if not re.search(BAKU, kalimat, re.I):
            w = re.findall(r'[^\W\d_]+', kalimat.lower())
            hasil.update(tuple(w[i:i + KATA]) for i in range(len(w) - KATA + 1))
    return hasil


def khas(d):
    """Bukan nomor subbab, sumbu grafik, atau deret yang kebetulan urut."""
    v = [float(x.replace(',', '.')) for x in d]
    return len(set(d)) >= 5 and v != sorted(v) and v != sorted(v, reverse=True) and sum(len(x) >= 4 for x in d) >= 4


def deret(t):
    a = re.findall(r'(?<![\d.,])\d+[.,]\d+(?![\d.,]*\d)', t)
    return {tuple(a[i:i + DERET]) for i in range(len(a) - DERET + 1) if khas(a[i:i + DERET])}


def antar(berkas):
    """Pasangan paper yang berbagi banyak potongan teks atau deret angka."""
    hasil = []
    for nama, f, kurang in (('TEKS SAMA', potongan, MINIMAL), ('ANGKA SAMA', deret, 1)):
        di = collections.defaultdict(list)
        for i, (_, t) in enumerate(berkas):
            for x in f(t):
                di[x].append(i)
        pasang = collections.defaultdict(list)
        for x, l in di.items():
            if 2 <= len(l) <= 60:
                for a in range(len(l)):
                    for b in range(a + 1, len(l)):
                        pasang[l[a], l[b]].append(x)
        for (a, b), x in sorted(pasang.items(), key=lambda v: -len(v[1])):
            if len(x) >= kurang:
                hasil.append((nama, f'{berkas[a][0]} dan {berkas[b][0]}', f'{len(x)} potongan sama, misalnya: "{" ".join(min(x))}"'))
    return hasil


def main():
    p = argparse.ArgumentParser()
    p.add_argument('paper', nargs='+')
    p.add_argument('--csv')
    a = p.parse_args()
    berkas = [(os.path.basename(j), badan(open(j, encoding='utf-8-sig', errors='replace').read())) for j in a.paper]
    temuan = []
    for n, t in berkas:
        if len(t) < 3000:
            print(f'PERHATIAN: {n} hanya {len(t)} karakter. Pakai naskah lengkap, bukan abstrak.')
        temuan += [(s, n, k) for s, k in satu(t)]
    temuan += antar(berkas)
    n = collections.Counter(t[0] for t in temuan)
    print(f'{len(berkas)} paper diperiksa. ' + (', '.join(f'{k} {v}' for k, v in n.items()) or 'Tidak ada sinyal di teks') + '.\n')
    for s, di, k in temuan:
        print(f'{s} | {di}\n    {k}')
    if len(berkas) == 1:
        print('\nTeks dan angka yang sama antar paper belum diperiksa karena hanya ada satu berkas.')
    print('\nSinyal bukan bukti paper mill. Paper tanpa sinyal juga belum tentu bersih.')
    if a.csv:
        with open(a.csv, 'w', newline='', encoding='utf-8-sig') as f:
            csv.writer(f).writerows([('sinyal', 'paper', 'keterangan')] + temuan)


if __name__ == '__main__':
    main()
