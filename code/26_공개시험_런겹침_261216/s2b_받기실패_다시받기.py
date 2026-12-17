# -*- coding: utf-8 -*-
"""s2 에서 받기 실패(fetch_failed)로 남은 런을 다시 받아 같은 줄에 덮어쓴다 (2026-12-17).

    python s2b_받기실패_다시받기.py PRJEB44885 [다른 연구 ...]

- 받는 법 · 읽는 법은 s2 와 같다(s2 의 headers · parse 를 그대로 불러 씀 — R1 앞 16 KB · 첫 3읽기).
- 고른 연구의 fetch_failed 줄만 다시 받는다. 받으면 그 줄을 s2 와 같은 꼴(status · n_headers · first_header ·
  instrument · run_number · flowcell · run_id · fetched_on)로 바꾸고, 또 실패하면 그 줄은 그대로 둔다.
- 줄 순서 · 다른 줄은 건드리지 않는다. ENA 가 403 · 연결 끊김을 자주 돌려줘 한 런에 다섯 번까지 쉬었다가 다시 한다.
- 12/17: 07(PRJEB44885)의 4개(0주 2 · 2주 1 · 4주 1)를 이렇게 다시 받았다 → 다음에 s4 를 다시 돌린다.
"""
import csv, datetime, importlib.util, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('s2', HERE / 's2_런정보_받기.py')
s2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s2)                      # main() 은 돌지 않음(__main__ 아님)

studies = set(sys.argv[1:])
if not studies:
    sys.exit('연구 번호를 하나 이상 주세요 (예: PRJEB44885)')

src = {r['run_accession']: r for r in csv.DictReader(open(s2.SRC, encoding='utf-8'), delimiter='\t')}
rows = list(csv.DictReader(open(s2.CACHE, encoding='utf-8'), delimiter='\t'))
todo = [r for r in rows if r['study'] in studies and r['status'].startswith('fetch_failed')]
print(f'다시 받을 런 {len(todo)}개:', ', '.join(r['run_accession'] for r in todo), flush=True)

for r in todo:
    acc = r['run_accession']
    for k in range(5):
        try:
            hs = s2.headers(src[acc]['fastq_ftp'])
            break
        except Exception as e:
            hs = None
            print(f'  {acc} {k + 1}번째 실패: {type(e).__name__}', flush=True)
            time.sleep(10 * (k + 1))
    if hs is None:
        print(f'  {acc} 그대로 둠(다섯 번 실패)')
        continue
    ps = [s2.parse(h) for h in hs]
    ids = {p[3] for p in ps if p}
    r.update(n_headers=len(hs), first_header=(hs[0][:120] if hs else ''),
             fetched_on=datetime.date.today().isoformat(), instrument='', run_number='', flowcell='', run_id='')
    if len(ids) == 1 and all(ps):
        inst, runno, fc, rid = ps[0]
        r.update(status='ok', instrument=inst, run_number=runno, flowcell=fc, run_id=rid)
    elif len(ids) > 1:
        r.update(status='ok_mixed', run_id='mixed:' + '+'.join(sorted(ids)))
    else:
        r.update(status='ok_no_runfield')
    print(f"  {acc} {r['sample_alias']} → {r['status']} {r['run_id']}", flush=True)

with open(s2.CACHE, 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=s2.FIELDS, delimiter='\t', lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)
print('씀:', Path(s2.CACHE).name)
