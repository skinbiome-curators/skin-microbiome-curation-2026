# -*- coding: utf-8 -*-
"""'가' 층 시험의 시료마다 비교 라벨(시점)과 음성 대조 여부를 정한다 (2026-12-16).

규칙(시험마다 · 시료 이름 또는 ENA 시료 속성에서):
  PRJEB44885(07)   alias P1-{0,2,4}-S##          → 0W · 2W · 4W
  PRJNA1015385     alias ##X_{nW}                  → nW
  PRJNA1559233     alias D{n}_##                   → Dn
  PRJNA495639      alias ...assessment.time.d{n}   → dn
  PRJNA640303      alias day{n}_... 또는 {사람}{부위}{n} → dayn
  PRJNA757535/525  title Bacterial|Fungi{BL|W#}###{CV|FH} → BL · W#
  PRJNA902366      alias S{1,2}[ _]T{n}-##         → Tn (S1 · S2 는 따로 본다 → 'S1:T6')
  PRJEB22907       속성 timepoint                  → 그 값
  PRJNA1271780     속성 time_point                 → 그 값
  PRJEB27311 · PRJNA1126159                         → 라벨 해석 필요(판단 불가)
음성 대조: 이름에 blank · empty · NC- · neg · control 이 있는 시료(PRJEB27311 의 CON 은 건강 대조군이라 빼지 않음).
"""
import csv, os, re, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]                 # 저장소 뿌리
DATA = ROOT / 'data' / '공개시험_런겹침_261216'
RES = ROOT / 'results' / '2_공개시험_런겹침'   # 2026-12-17 분류 폴더
rows = [r for r in csv.DictReader(open(DATA / '시료목록_ENA.tsv', encoding='utf-8'), delimiter='\t') if r['층'] == '가']
NEG = re.compile(r'blank|empty|\bNC-|^NC|negative|neg[-_ ]?ctrl|\bntc\b|extraction.?control|water', re.I)


def attrs(accs, key):
    out = {}
    for i in range(0, len(accs), 100):
        chunk = accs[i:i + 100]
        url = 'https://www.ebi.ac.uk/ena/browser/api/xml/' + ','.join(chunk)
        for k in range(3):
            try:
                xml = urllib.request.urlopen(url, timeout=120).read().decode('utf-8'); break
            except Exception:
                time.sleep(3 * (k + 1))
        for block in re.findall(r'<SAMPLE .*?</SAMPLE>', xml, re.S):
            acc = re.search(r'accession="([^"]+)"', block).group(1)
            m = re.search(r'<TAG>' + key + r'</TAG>\s*<VALUE>(.*?)</VALUE>', block, re.S)
            out[acc] = m.group(1).strip() if m else ''
    return out


need = {'PRJEB22907': 'timepoint', 'PRJNA1271780': 'time_point'}
fetched = {}
for s, key in need.items():
    accs = sorted({r['sample_accession'] for r in rows if r['study'] == s})
    fetched.update(attrs(accs, key))
    print(s, '속성 받음', sum(1 for a in accs if fetched.get(a)), '/', len(accs), flush=True)


def label(r):
    s, t, a = r['study'], r['sample_title'], r['sample_alias']
    name = f'{t} {a}'
    if NEG.search(name) and not (s == 'PRJEB27311' and '-CON-' in name):
        return 'NEG'
    if s == 'PRJEB44885':
        m = re.match(r'P1-(\d)-S\d+', a); return f'{m.group(1)}W' if m else ''
    if s == 'PRJNA1015385':
        m = re.search(r'_(\d+W)\b', a); return m.group(1) if m else ''
    if s == 'PRJNA1559233':
        m = re.match(r'(D\d+)_', a); return m.group(1) if m else ''
    if s == 'PRJNA495639':
        m = re.search(r'assessment\.time\.(d\d+)', a); return m.group(1) if m else ''
    if s == 'PRJNA640303':
        m = re.match(r'(day\d+)_', a) or re.match(r'^\d+[a-z](\d+)$', a)
        if not m: return ''
        return m.group(1) if m.group(1).startswith('day') else 'day' + m.group(1)
    if s in ('PRJNA757535', 'PRJNA757525'):
        m = re.match(r'(?:Bacterial|Fungi)(BL|W\d)\d{3}(?:CV|FH)$', t); return m.group(1) if m else ''
    if s == 'PRJNA902366':
        m = re.search(r'(S[12])[ _](T\d+)', name); return f'{m.group(1)}:{m.group(2)}' if m else ''
    if s in need:
        return fetched.get(r['sample_accession'], '')
    return ''   # PRJEB27311 · PRJNA1126159 — 라벨 해석 필요


out = []
for r in rows:
    out.append({'study': r['study'], 'run_accession': r['run_accession'], 'sample_accession': r['sample_accession'],
                'sample_title': r['sample_title'], 'sample_alias': r['sample_alias'], 'label': label(r)})
with open(RES / '공개시험_런겹침_라벨_261216.tsv', 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(out)
from collections import Counter, defaultdict
by = defaultdict(Counter)
for o in out: by[o['study']][o['label'] or '(라벨 없음)'] += 1
for s in sorted(by): print(s, dict(by[s].most_common(12)))
