"""의약품안전나라 행정처분정보 — 지금 공개 중인 화장품 처분 전체와 상세(위반내용 · 처분사항 · 근거법령)를 받는다.

쓰는 법: python -I c1_식약처_받기.py <결과 폴더>
결과: 결과 폴더/식약처_처분.tsv
"""
import html
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[1]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
BASE = 'https://nedrug.mfds.go.kr'


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def text(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


seqs = []
first = get(f'{BASE}/pbp/CCBAO01?searchYn=true&searchTypeCode=C&limit=50&page=1')
tot = int(re.search(r'총\s*([0-9,]+)\s*건', text(first)).group(1).replace(',', ''))
npage = (tot + 49) // 50
print('화장품 처분(공개 중):', tot, '· 쪽', npage, flush=True)
for p in range(1, npage + 1):
    s = first if p == 1 else get(f'{BASE}/pbp/CCBAO01?searchYn=true&searchTypeCode=C&limit=50&page={p}')
    for q in re.findall(r'dispsApplySeq=(\d+)', s):
        if q not in seqs:
            seqs.append(q)
    time.sleep(0.3)
print('상세 번호:', len(seqs), flush=True)


def field(t, name, nxt):
    """‘위반내용 위반내용 …’처럼 이름이 두 번 나오는 표에서 값을 꺼낸다."""
    m = re.search(re.escape(name) + r'\s+(.*?)\s+(?:' + '|'.join(map(re.escape, nxt)) + ')', t)
    return m.group(1).strip() if m else ''


def detail(q):
    t = text(get(f'{BASE}/pbp/CCBAO01/getItem?&dispsApplySeq={q}'))
    i = t.find('업체명')
    t = t[i:t.find('목록 개인정보처리방침')] if i >= 0 else t
    ent = field(t, '업체명', ['업종'])
    date = field(t, '처분일자', ['공개종료일자'])
    viol = field(t, '위반내용 위반내용', ['처분사항'])
    disp = field(t, '처분사항', ['처분사항', '근거법령'])
    law = field(t, '근거법령', ['근거법령', '위반품목'])
    time.sleep(0.2)
    return [q, ent, date, viol, disp, law, t[:3000]]


with ThreadPoolExecutor(max_workers=3) as ex:
    rows = list(ex.map(detail, seqs))
with open(os.path.join(OUT, '식약처_처분.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write('번호\t업체\t처분일자\t위반내용\t처분사항\t근거법령\t상세글자\n')
    for r in rows:
        f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')
print('저장:', len(rows), flush=True)
