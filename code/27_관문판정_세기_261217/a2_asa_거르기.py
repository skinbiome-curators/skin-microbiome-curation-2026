"""받은 ASA 판정문에서 미생물 · 측정 낱말이 든 판정을 고른다(세는 규칙 A — 같은 폴더 README).

쓰는 법: python -I a2_asa_거르기.py <판정문 폴더(asa_txt)> <결과 폴더>
결과: 결과 폴더/asa_걸린판정.tsv (파일 · 날짜 · 결과 · 미생물 낱말 · 측정 낱말 · 앞부분)
"""
import csv
import os
import re
import sys

TXT, OUT = sys.argv[1], sys.argv[2]
MIC = re.compile(r'\b(microbiome|microbiota|microbial|biome|flora|bacteria|bacterial|probiotics?|prebiotics?|postbiotics?)\b', re.I)
MEA = re.compile(r'\b(sequencing|16S|contaminat\w*|batch effects?|relative abundance)\b', re.I)
DATE = re.compile(r'(\d{1,2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})')

rows = []
files = sorted(os.listdir(TXT))
for fn in files:
    t = open(os.path.join(TXT, fn), encoding='utf-8').read()
    # 판정문 본문만(메뉴 글자 앞부분을 건너뜀)
    i = t.find('ASA Ruling on')
    body = t[i:] if i >= 0 else t
    mic = sorted(set(m.group(1).lower() for m in MIC.finditer(body)))
    mea = sorted(set(m.group(1).lower() for m in MEA.finditer(body)))
    if not mic and not mea:
        continue
    d = DATE.search(body)
    dec = re.search(r'\b(Upheld in part|Not upheld|Upheld)\b', body)
    rows.append([fn, d.group(1) if d else '', dec.group(1) if dec else '', ' · '.join(mic), ' · '.join(mea), body[:600]])

with open(os.path.join(OUT, 'asa_걸린판정.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['파일', '날짜', '결과', '미생물낱말', '측정낱말', '앞부분'])
    w.writerows(rows)
print('판정문', len(files), '· 걸린 판정', len(rows))
