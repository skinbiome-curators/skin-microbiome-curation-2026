# -*- coding: utf-8 -*-
"""s1 — 포함한 연구(층 ≠ 제외)의 시료 목록을 ENA 에서 받는다 (2026-12-16 · 메타데이터만 · 서열은 안 받음).

실행: python s1_시료목록.py             (파일이 있으면 그대로 둠)
      python s1_시료목록.py --download  (ENA 에서 다시 받음)
출력: data/공개시험_런겹침_261216/시료목록_ENA.tsv
"""
import csv, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / '공개시험_런겹침_261216'
RES = ROOT / 'results' / '2_공개시험_런겹침'   # 2026-12-17 분류 폴더
OUT = DATA / '시료목록_ENA.tsv'
F = 'run_accession,sample_accession,sample_title,sample_alias,library_strategy,library_layout,instrument_model,collection_date,fastq_ftp'


def get(a):
    url = 'https://www.ebi.ac.uk/ena/portal/api/filereport?' + urllib.parse.urlencode(
        {'accession': a, 'result': 'read_run', 'fields': F, 'format': 'tsv', 'limit': 0})
    err = ''
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return a, r.read().decode('utf-8')
        except Exception as e:
            err = type(e).__name__; time.sleep(2)
    return a, 'ERROR ' + err


def main():
    if OUT.exists() and '--download' not in sys.argv:
        print('있음 — 그대로 둠:', OUT); return
    st = [r for r in csv.DictReader(open(RES / '공개시험_런겹침_후보판정_261216.tsv', encoding='utf-8'), delimiter='\t') if r['층'] != '제외']
    with ThreadPoolExecutor(6) as ex:
        res = dict(ex.map(get, [s['study_accession'] for s in st]))
    rows = []
    for s in st:
        txt = res[s['study_accession']]
        if txt.startswith('ERROR') or not txt.strip():
            print('받지 못함', s['study_accession'], txt[:30]); continue
        for r in csv.DictReader(txt.splitlines(), delimiter='\t'):
            r['study'] = s['study_accession']; r['층'] = s['층']; rows.append(r)
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['study', '층'] + F.split(','), delimiter='\t', extrasaction='ignore')
        w.writeheader(); w.writerows(rows)
    print('런', len(rows), '· fastq 있는 런', sum(1 for r in rows if r['fastq_ftp']))


if __name__ == '__main__':
    main()
