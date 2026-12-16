"""받은 방심위 월별 현황 PDF 를 의결 단위로 나누고, 화장품 · 시험 · 실증 · 미생물 낱말을 표시한다.

쓰는 법: python -I b2_방심위_나누기.py <첨부 폴더> <결과 폴더>
결과: 결과 폴더/방심위_의결.tsv · 방심위_파일.tsv(파일별 글자 수 · 의결 수)
"""
import csv
import os
import re
import sys
import urllib.parse

import fitz

FD, OUT = sys.argv[1], sys.argv[2]
R = list(csv.DictReader(open(os.path.join(OUT, '방심위_글목록.tsv'), encoding='utf-8'), delimiter='\t'))

KW = {
    '화장품': r'화장품',
    '시험실증': r'실증|인체적용|인체 적용|임상|시험|논문|연구결과|연구 결과|테스트|SCI',
    '실증조항': r'실\s*증\s*책\s*임|제\s*8\s*조\s*\(\s*실\s*증',
    '미생물': r'마이크로바이옴|바이옴|유산균|프로바이오|미생물|[^가-힣]균[^형등일]|유익균|유해균|세균',
    '측정': r'시퀀싱|오염|16S|대조군|위약|눈가림|이중맹검|맹검|시험\s*조건|측정',
}
DEC = r'(과징금|관계자\s*징계|경고|주의|권고|의견제시|문제없음|해당없음|각하)'

files, recs = [], []
for r in R:
    if not r['저장이름']:
        continue
    name = urllib.parse.unquote(r['파일이름'])
    m = re.search(r'(20\d\d)\s*년\s*(\d{1,2})\s*월', r['제목'])
    ym = f'{m.group(1)}-{int(m.group(2)):02d}' if m else ''
    try:
        d = fitz.open(os.path.join(FD, r['저장이름']))
        t = '\n'.join(p.get_text() for p in d)
    except Exception:
        t = ''
    flat = re.sub(r'\s+', ' ', t)
    # 상품판매 파일만(2012–2014 은 방송광고 파일이 같은 글에 붙어 있음)
    kind = '방송광고' if ('방송광고' in name and '상품' not in name) else '상품판매'
    parts = re.split(r'(?=○)', flat) if flat.count('○') >= 1 else re.split(r'(?=20\d\d[.-]\s*\d{1,2}[.-]\s*\d{1,2}\.?\s*\()', flat)
    parts = [p for p in parts if len(p) > 80]
    files.append([ym, r['제목'], name, kind, len(flat), len(parts)])
    for i, p in enumerate(parts):
        flags = {k: ('1' if re.search(v, p) else '') for k, v in KW.items()}
        decs = re.findall(DEC, p[-300:])
        recs.append([ym, kind, name, str(i), decs[-1] if decs else '', flags['화장품'], flags['시험실증'],
                     flags['실증조항'], flags['미생물'], flags['측정'], p[:6000]])

with open(os.path.join(OUT, '방심위_파일.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['연월', '제목', '파일', '종류', '글자', '의결조각'])
    w.writerows(files)
with open(os.path.join(OUT, '방심위_의결.tsv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['연월', '종류', '파일', '순번', '결정', '화장품', '시험실증', '실증조항', '미생물', '측정', '글'])
    w.writerows(recs)
print('파일', len(files), '· 조각', len(recs))
