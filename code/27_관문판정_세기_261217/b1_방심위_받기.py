"""방심위 「정보마당 › 방송심의의결현황」에서 ‘상품판매’ 글(월별 상품판매방송 심의의결 현황)의 첨부를 모두 받는다.

쓰는 법: python -I b1_방심위_받기.py <받을 폴더> <결과 폴더>
결과: 결과 폴더/방심위_글목록.tsv (번호 · 제목 · 올린날 · 첨부ID · 순번 · 파일이름 · 저장이름)
이미 받은 첨부는 건너뛴다.
"""
import html
import os
import re
import sys
import time
import urllib.parse
import urllib.request

DL, OUT = sys.argv[1], sys.argv[2]
FD = os.path.join(DL, 'kc_files')
os.makedirs(FD, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
BASE = 'https://www.kocsc.or.kr'
Q = urllib.parse.quote('상품판매')


def get(url, binary=False, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
                return (data, r.headers.get('Content-Disposition', '')) if binary else data.decode('utf-8', 'replace')
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def cell(s):
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


rows, p = [], 1
while True:
    s = get(f'{BASE}/cop/bbs/selectBoardList.do?bbsId=info_Opinion_main&searchCnd=0&searchWrd={Q}&pageIndex={p}')
    i = s.find('<tbody')
    body = s[i:s.find('</tbody>', i)]
    trs = re.findall(r'<tr.*?</tr>', body, re.S)
    got = 0
    for tr in trs:
        tds = re.findall(r'<td.*?</td>', tr, re.S)
        if len(tds) < 3:
            continue
        no, title = cell(tds[0]), cell(tds[1])
        date = re.search(r'\d{4}-\d{2}-\d{2}', cell(tr))
        files = re.findall(r"fn_downFile\('([^']+)','(\d+)'\)", tr)
        rows.append([no, title, date.group(0) if date else '', files])
        got += 1
    print(f'목록 {p}쪽 · {got}개', flush=True)
    if got == 0 or p >= 40:
        break
    p += 1
    time.sleep(0.4)

out = []
for no, title, date, files in rows:
    if not files:
        out.append([no, title, date, '', '', '', ''])
    for fid, sn in files:
        fn = f'{fid}_{sn}.bin'
        path = os.path.join(FD, fn)
        name = ''
        meta = path + '.name'
        if os.path.exists(path) and os.path.exists(meta):
            name = open(meta, encoding='utf-8').read()
        else:
            data, cd = get(f'{BASE}/cmm/fms/FileDown.do?atchFileId={fid}&fileSn={sn}', binary=True)
            m = re.search(r'filename="?([^";]+)', cd)
            name = m.group(1) if m else ''
            try:
                name = name.encode('latin-1').decode('utf-8')
            except Exception:
                pass
            with open(path, 'wb') as f:
                f.write(data)
            with open(meta, 'w', encoding='utf-8') as f:
                f.write(name)
            time.sleep(0.4)
        out.append([no, title, date, fid, sn, name, fn])
    if len(out) % 20 == 0:
        print(f'  첨부 {len(out)}', flush=True)

with open(os.path.join(OUT, '방심위_글목록.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write('번호\t제목\t올린날\t첨부ID\t순번\t파일이름\t저장이름\n')
    for r in out:
        f.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
print('글', len(rows), '· 첨부', sum(1 for r in out if r[3]), flush=True)
