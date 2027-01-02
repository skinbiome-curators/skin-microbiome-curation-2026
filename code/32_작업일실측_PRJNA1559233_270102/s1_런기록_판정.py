#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
32 · s1 — PRJNA1559233 시료별 런 기록 · 런 × 시점 교차표 · 판정 (2027-01-02 · 작업일 실측 보고서 2호 1–3단계)

입력
  data/작업일실측_PRJNA1559233/ena_filereport.tsv   ENA 파일 목록(01/02 받음)
  FASTQ(저장소 밖): C:/Users/109so/micro3_raw/PRJNA1559233/fastq/<run>.fastq.gz — 짝을 합친 읽기(약 400–427bp)
규칙
  - 시점 · 참여자: sample_alias 'D28_22' = 시점 D28 · 참여자 22 (12/16 코드 26 s3 와 같은 규칙)
  - 런: 읽기 머리줄 `FT150039059L1C001R…` 의 앞 11자 = MGI 플로셀 ID · 다음 2자 = 레인(코드 26 은 플로셀을 런으로 봄)
  - 모든 읽기를 센다(맛보기 아님) — 한 시료가 여러 플로셀에 나뉘었는지까지 본다
  - 판정(코드 26 s4 와 같은 말): 한 런 · 섞임 · 일부 겹침 · 갈림
출력(results/7_작업일실측_PRJNA1559233/)
  시료별_런기록.tsv · 런x시점.tsv(주 플로셀 기준) · 조합x시점.tsv · s1_요약.json
"""
import csv, gzip, json, os, re, sys, collections
from concurrent.futures import ProcessPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FQ = 'C:/Users/109so/micro3_raw/PRJNA1559233/fastq'
OUT = os.path.join(ROOT, 'results', '7_작업일실측_PRJNA1559233')
HDR = re.compile(r'^@\S+\s+([A-Z]{1,2}\d{6,12})(L\d)')

def scan(run):
    fc = collections.Counter(); n = 0; lens = []
    with gzip.open(os.path.join(FQ, run + '.fastq.gz'), 'rt') as f:
        for i, line in enumerate(f):
            if i % 4 == 0:
                m = HDR.match(line)
                fc[(m.group(1), m.group(2)) if m else ('?', '?')] += 1; n += 1
            elif i % 4 == 1:
                lens.append(len(line.strip()))
    lens.sort()
    return run, n, dict(fc), lens[len(lens) // 2]

def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'data/작업일실측_PRJNA1559233/ena_filereport.tsv'), encoding='utf-8'), delimiter='\t'))
    with ProcessPoolExecutor(12) as ex:
        res = {r[0]: r for r in ex.map(scan, [r['run_accession'] for r in rows])}
    os.makedirs(OUT, exist_ok=True)
    table = []
    for r in rows:
        run, n, fc, medlen = res[r['run_accession']]
        t, p = r['sample_alias'].split('_')
        main_fc = max(fc, key=fc.get)
        table.append(dict(연구번호='PRJNA1559233', 참여자=f'P{int(p):02d}', 시점=t, 시료이름=r['sample_alias'],
                          ENA_런=r['run_accession'], ENA_시료=r['sample_accession'], 메타데이터_장비=r['instrument_model'],
                          플로셀=main_fc[0], 레인=main_fc[1], 플로셀_수=len(fc),
                          플로셀별_읽기=';'.join(f'{a}{b}:{c}' for (a, b), c in sorted(fc.items())),
                          읽기수=n, ENA_읽기수=r['read_count'], 읽기길이_중앙=medlen))
    order = {'D0': 0, 'D14': 1, 'D28': 2}
    table.sort(key=lambda d: (order[d['시점']], d['참여자']))
    with open(os.path.join(OUT, '시료별_런기록.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), delimiter='\t'); w.writeheader(); w.writerows(table)
    ct = collections.Counter((d['시점'], d['플로셀']) for d in table)
    fcs = sorted({d['플로셀'] for d in table}); tps = ['D0', 'D14', 'D28']
    with open(os.path.join(OUT, '런x시점.tsv'), 'w', encoding='utf-8', newline='') as f:
        f.write('시점\t' + '\t'.join(fcs) + '\t합\n')
        for t in tps:
            f.write(t + '\t' + '\t'.join(str(ct[(t, c)]) for c in fcs) + f'\t{sum(ct[(t, c)] for c in fcs)}\n')
    per_t = {t: {c for c in fcs if ct[(t, c)]} for t in tps}
    if len(fcs) == 1: verdict = '한 런'
    elif all(per_t[t] == set(fcs) for t in tps): verdict = '섞임'
    elif all(not (per_t[a] & per_t[b]) for a in tps for b in tps if a < b): verdict = '갈림'
    else: verdict = '일부 겹침'
    subj = collections.defaultdict(dict)
    for d in table: subj[d['참여자']][d['시점']] = d['플로셀']
    same_all = sum(1 for s in subj.values() if len(s) == 3 and len(set(s.values())) == 1)
    summ = dict(시료=len(table), 참여자=len(subj), 플로셀=fcs, 판정=verdict,
                런x시점={t: {c: ct[(t, c)] for c in fcs} for t in tps},
                세_시점_같은_플로셀_참여자=same_all,
                여러_플로셀에_나뉜_시료=sum(1 for d in table if d['플로셀_수'] > 1),
                읽기수_ENA와_다름=sum(1 for d in table if str(d['읽기수']) != d['ENA_읽기수']),
                메타데이터_장비=sorted({d['메타데이터_장비'] for d in table}))
    # 플로셀 조합(한 시료가 두 플로셀에 나뉘어 읽힌 경우가 있다 · 01/02 전체 읽기로 확인)
    for d in table:
        d['조합'] = '+'.join(sorted(kv.rsplit(':', 1)[0][:11] for kv in d['플로셀별_읽기'].split(';')))
    combos = sorted({d['조합'] for d in table}, key=lambda c: (-sum(1 for d in table if d['조합'] == c), c))
    cc = collections.Counter((d['시점'], d['조합']) for d in table)
    with open(os.path.join(OUT, '조합x시점.tsv'), 'w', encoding='utf-8', newline='') as f:
        f.write('시점\t' + '\t'.join(combos) + '\n')
        for t in tps: f.write(t + '\t' + '\t'.join(str(cc[(t, c)]) for c in combos) + '\n')
    pres = collections.Counter((d['시점'], fc) for d in table for fc in d['조합'].split('+'))
    fc_all = sorted({fc for d in table for fc in d['조합'].split('+')})
    summ['플로셀_조합x시점'] = {t: {c: cc[(t, c)] for c in combos if cc[(t, c)]} for t in tps}
    summ['플로셀별_시료_있음x시점'] = {t: {fc: pres[(t, fc)] for fc in fc_all} for t in tps}
    summ['맛보기와_다름'] = '12/16 코드 26 은 시료마다 첫 3읽기만 봐서, 두 플로셀에 나뉜 시료를 첫 읽기의 플로셀로만 셌다 — 판정(일부 겹침)은 같음'
    with open(os.path.join(OUT, '시료별_런기록.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), delimiter='\t'); w.writeheader(); w.writerows(table)
    json.dump(summ, open(os.path.join(OUT, 's1_요약.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
