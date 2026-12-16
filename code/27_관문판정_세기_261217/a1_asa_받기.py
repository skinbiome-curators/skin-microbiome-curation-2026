"""영국 ASA 공식 판정(2019-01-01 – 2026-12-17) 목록과 판정문을 받는다.

쓰는 법: python -I a1_asa_받기.py <받을 폴더> <결과 폴더>
- 목록: rulings.html(1쪽 GET) + /page-types/ruling_page/_filteredRuling/ (2쪽부터 POST)
- 판정문: 각 /rulings/*.html 의 main-content 글자만 저장(받을 폴더/asa_txt/)
- 결과: 결과 폴더/asa_목록.tsv (url · 업체 · 결과 · 매체 · 날짜 · 요약 · 받음)
이미 받은 판정문은 건너뛴다(끊겨도 다시 돌리면 이어 받음).
"""
import html
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

DL, OUT = sys.argv[1], sys.argv[2]
TXT = os.path.join(DL, 'asa_txt')
os.makedirs(TXT, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
BASE = 'https://www.asa.org.uk'
FROM, TO = '01/01/2019', '17/12/2026'


def get(url, data=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:  # 다시 시도
            if k == tries - 1:
                raise
            time.sleep(2 + 3 * k)


def text(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


def items(s):
    """목록 쪽에서 판정 항목을 꺼낸다."""
    out = []
    for m in re.finditer(r'<a[^>]+href="(/rulings/[A-Za-z0-9_.-]+\.html)"[^>]*>(.*?)</a>', s, re.S):
        out.append((m.group(1), text(m.group(2))))
    return out


# 1) 목록
first = get(f'{BASE}/codes-and-rulings/rulings.html?from_date={FROM}&to_date={TO}')
tot = re.findall(r'data-total-page="(\d+)"[^>]*data-tab="tab-1"', first) or re.findall(r'data-total-page="(\d+)"', first)
total_pages = int(tot[0])
m = re.search(r'Rulings \((\d+)\)', text(first))
print('판정 수(사이트 표시):', m.group(1) if m else '?', '· 쪽 수:', total_pages, flush=True)
pages = {1: first}
for p in range(2, total_pages + 1):
    body = urllib.parse.urlencode({'page': p, 'q': '', 'date_period': '', 'topic': '', 'decision': '', 'media_type': '',
                                   'capCode': '', 'bCapCode': '', 'from_date': FROM, 'to_date': TO,
                                   'complexity_type': 'Formal', 'sort_order': ''}).encode()
    pages[p] = get(f'{BASE}/page-types/ruling_page/_filteredRuling/', data=body)
    if p % 10 == 0:
        print(f'  목록 {p}/{total_pages}', flush=True)
    time.sleep(0.3)

rows, seen = [], set()
for p in sorted(pages):
    s = pages[p]
    # 항목 덩어리: 링크 + 그 뒤 글자(결과 · 매체 · 날짜 · 요약)
    for m in re.finditer(r'href="(?:https?://www\.asa\.org\.uk)?(/rulings/[A-Za-z0-9_.-]+\.html)"', s):
        u = m.group(1)
        if u in seen:
            continue
        seen.add(u)
        chunk = text(s[m.start():m.start() + 2500])
        d = re.search(r'(\d{2} (?:January|February|March|April|May|June|July|August|September|October|November|December) \d{4})', chunk)
        dec = re.search(r'\b(Upheld in part|Not upheld|Upheld)\b', chunk)
        rows.append([BASE + u, chunk[:120], dec.group(1) if dec else '', d.group(1) if d else '', chunk[:400]])
print('목록에서 꺼낸 판정 주소:', len(rows), flush=True)


# 2) 판정문
def fetch(row):
    url = row[0]
    fn = os.path.join(TXT, url.rsplit('/', 1)[1].replace('.html', '.txt'))
    if os.path.exists(fn) and os.path.getsize(fn) > 200:
        return url, 'have'
    s = get(url)
    i = s.find('class="main-content"')
    j = s.find('footer-top', i)
    body = text(s[i:j] if i >= 0 else s)
    with open(fn, 'w', encoding='utf-8') as f:
        f.write(body)
    time.sleep(0.2)
    return url, 'ok'


done = {}
t0 = time.time()
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = {ex.submit(fetch, r): r[0] for r in rows}
    for n, f in enumerate(as_completed(futs), 1):
        u = futs[f]
        try:
            done[u] = f.result()[1]
        except Exception as e:
            done[u] = 'fail:' + type(e).__name__
        if n % 100 == 0 or n == len(rows):
            print(f'  판정문 {n}/{len(rows)} · {time.time() - t0:.0f}초', flush=True)

with open(os.path.join(OUT, 'asa_목록.tsv'), 'w', encoding='utf-8', newline='') as f:
    f.write('url\t머리\t결과\t날짜\t요약\t받음\n')
    for r in rows:
        f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\t' + done.get(r[0], '') + '\n')
print('실패:', sum(1 for v in done.values() if v.startswith('fail')), flush=True)
