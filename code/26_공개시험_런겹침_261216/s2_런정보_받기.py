# -*- coding: utf-8 -*-
"""공개 피부 마이크로바이옴 시험의 시퀀싱 런 정보를 FASTQ 머리줄에서 읽는다 (2026-12-16).

기준(12/16 고정): '가' 층(화장품 · 스킨케어 · 비의약 국소 제품)은 모든 런, 나머지 층은 연구마다 최대 150런(시드 20261216 무작위).
사람 서열이 아닌 RNA-seq 연구(PRJNA489001 · PRJNA593988)는 뺀다.
런마다 R1 FASTQ 앞 16 KB 만 받아 첫 3읽기의 머리줄에서 기기:런:플로셀을 읽는다(코드 24 방식).
결과는 results/2_공개시험_런겹침/공개시험_런겹침_런정보_261216.tsv 에 한 줄씩 쌓는다 — 다시 돌리면 받은 것은 건너뛴다.
12/16 바꿈(받는 양만 · 판정 기준은 그대로): ① 연구마다 런 5개를 먼저 받아 보고(맛보기), 5개 모두 머리줄에 런 정보가 없으면
그 연구는 '런 정보 없음'으로 보고 나머지는 받지 않는다 ② 동시 요청 8 → 16 ③ MGI(DNBSEQ) 머리줄의 플로셀(예: FL100001502L1C001R...)도 런으로 읽는다.
"""
import csv, datetime, os, random, re, sys, threading, time, urllib.request, zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]                 # 저장소 뿌리
DATA = ROOT / 'data' / '공개시험_런겹침_261216'
RES = ROOT / 'results' / '2_공개시험_런겹침'   # 2026-12-17 분류 폴더
SRC = str(DATA / '시료목록_ENA.tsv')
CACHE = str(RES / '공개시험_런겹침_런정보_261216.tsv')
PROBE_OUT = str(RES / '공개시험_런겹침_맛보기_261216.tsv')
SEED, CAP, N_HEAD, PROBE, WORKERS = 20261216, 150, 3, 5, 16
DROP = {'PRJNA489001', 'PRJNA593988'}
FIELDS = ['study', '층', 'run_accession', 'sample_title', 'sample_alias', 'status', 'n_headers', 'first_header',
          'instrument', 'run_number', 'flowcell', 'run_id', 'fetched_on']
# 기기:런:플로셀:레인:타일: (Casava 1.8 이후) — 머리줄 안 어디에 있어도 읽는다
ILLUMINA = re.compile(r'(?:^@|\s|^@\S*?\s?)([A-Za-z][A-Za-z0-9_-]*):(\d+):([A-Za-z0-9-]+):(\d+):(\d+):')


MGI = re.compile(r'(?:^@\S*\s|^@)([A-Z]{1,2}\d{8,11})L(\d)C\d{3}R\d{3}')


def parse(h):
    m = ILLUMINA.search(h or '')
    if not m:
        g = MGI.search(h or '')
        if g:
            return 'MGI', '', g.group(1), 'MGI:' + g.group(1)
        return None
    inst, runno, fc = m.group(1), m.group(2), m.group(3)
    return inst, runno, fc, f'{inst}:{runno}:{fc}'


def headers(ftp):
    url = 'https://' + ftp.split(';')[0]
    req = urllib.request.Request(url, headers={'Range': 'bytes=0-16383'})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    text = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw).decode('utf-8', 'replace').split('\n')
    return [text[4 * i].strip() for i in range(N_HEAD) if 4 * i < len(text) and text[4 * i].startswith('@')]


def select():
    rows = [r for r in csv.DictReader(open(SRC, encoding='utf-8'), delimiter='\t')
            if r['fastq_ftp'] and r['study'] not in DROP]
    by = {}
    for r in rows:
        by.setdefault(r['study'], []).append(r)
    rnd = random.Random(SEED)
    out = []
    for s in sorted(by):
        rr = sorted(by[s], key=lambda r: r['run_accession'])
        if rr[0]['층'] != '가' and len(rr) > CAP:
            rr = sorted(rnd.sample(rr, CAP), key=lambda r: r['run_accession'])
        out += rr
    return out


def main():
    todo = select()
    done = set()
    if os.path.exists(CACHE):
        done = {r['run_accession'] for r in csv.DictReader(open(CACHE, encoding='utf-8'), delimiter='\t')
                if not r['status'].startswith('fetch_failed')}
    allsel = todo
    by = {}
    for r in allsel:
        by.setdefault(r['study'], []).append(r)
    probe = [r for s_ in by for r in by[s_][:PROBE] if r['run_accession'] not in done]
    print(f'맛보기 {len(probe)}개', flush=True)
    run_fetch(probe, done)
    cached = list(csv.DictReader(open(CACHE, encoding='utf-8'), delimiter='\t'))
    has_run = {c['study'] for c in cached if c['status'] in ('ok', 'ok_mixed')}
    tried = defaultdict(int)
    for c in cached:
        if not c['status'].startswith('fetch_failed'):
            tried[c['study']] += 1
    skip = {s_ for s_ in by if s_ not in has_run and tried[s_] >= min(PROBE, len(by[s_]))}
    with open(PROBE_OUT, 'w', encoding='utf-8', newline='') as f:
        f.write('study\t층\t런정보\t고른런\n')
        for s_ in sorted(by):
            f.write(f"{s_}\t{by[s_][0]['층']}\t{'있음' if s_ in has_run else ('없음' if s_ in skip else '미정')}\t{len(by[s_])}\n")
    done = {c['run_accession'] for c in cached if not c['status'].startswith('fetch_failed')}
    todo = [r for r in allsel if r['study'] not in skip and r['run_accession'] not in done]
    print(f'런 정보 있음 {len(has_run)}개 연구 · 없음 {len(skip)}개 · 이어 받을 런 {len(todo)}개', flush=True)
    run_fetch(todo, done)
    rows = list(csv.DictReader(open(CACHE, encoding='utf-8'), delimiter='\t'))
    from collections import Counter
    print('상태:', dict(Counter(r['status'].split(':')[0] for r in rows)))


def run_fetch(todo, done):
    if not todo:
        return
    new = not os.path.exists(CACHE)
    fh = open(CACHE, 'a', encoding='utf-8', newline='')
    w = csv.DictWriter(fh, fieldnames=FIELDS, delimiter='\t', lineterminator='\n', extrasaction='ignore')
    if new:
        w.writeheader()
    lock = threading.Lock()

    def job(r):
        row = {k: r.get(k, '') for k in ('study', '층', 'run_accession', 'sample_title', 'sample_alias')}
        row['fetched_on'] = datetime.date.today().isoformat()
        err = ''
        for k in range(3):
            try:
                hs = headers(r['fastq_ftp'])
                ps = [parse(h) for h in hs]
                ids = {p[3] for p in ps if p}
                row.update(n_headers=len(hs), first_header=(hs[0][:120] if hs else ''))
                if len(ids) == 1 and all(ps):
                    inst, runno, fc, rid = ps[0]
                    row.update(status='ok', instrument=inst, run_number=runno, flowcell=fc, run_id=rid)
                elif len(ids) > 1:
                    row.update(status='ok_mixed', run_id='mixed:' + '+'.join(sorted(ids)))
                else:
                    row.update(status='ok_no_runfield')
                return row
            except Exception as e:
                err = type(e).__name__
                time.sleep(2 * (k + 1))
        row.update(status='fetch_failed: ' + err, n_headers=0)
        return row

    t0, n = time.time(), 0
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for fut in as_completed([ex.submit(job, r) for r in todo]):
            row = fut.result()
            with lock:
                w.writerow(row); fh.flush()
            n += 1
            if n % 250 == 0 or n == len(todo):
                print(f'  {n}/{len(todo)} · {time.time() - t0:.0f}초', flush=True)
    fh.close()


if __name__ == '__main__':
    main()
