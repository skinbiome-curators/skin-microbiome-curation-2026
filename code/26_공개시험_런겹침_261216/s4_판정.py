# -*- coding: utf-8 -*-
"""시험마다 '비교하는 시점이 시퀀싱 런과 겹쳤나'를 판정한다 (2026-12-16 · 기준은 12/16 중간 보고 ① 에서 고정).

판정(라벨이 있는 '가' 층):
  한 런      — 라벨이 있는 시료가 모두 한 런 → 겹칠 수 없음
  섞임       — 런이 여럿이고, 모든 런에 모든 시점이 함께 있음
  일부 겹침  — 그 사이
  갈림       — 런이 여럿이고, 어느 두 시점도 같은 런을 함께 쓰지 않음 (07)
  판단 불가  — 라벨 없음 · 런 정보(머리줄) 없는 시료가 절반 넘음
보조(라벨 없는 층 · 연구마다 최대 150런): 런 정보가 있는 시료가 쓴 런 수 — 1 = 한 런 · 2 이상 = 여러 런.
음성 대조(NEG): 라벨 표의 NEG 시료 수와, 그 시료가 쓴 런 수.
"""
import csv, os, sys, itertools
from collections import defaultdict, Counter
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]                 # 저장소 뿌리
DATA = ROOT / 'data' / '공개시험_런겹침_261216'
RES = ROOT / 'results' / '2_공개시험_런겹침'   # 2026-12-17 분류 폴더
cache = {r['run_accession']: r for r in csv.DictReader(open(RES / '공개시험_런겹침_런정보_261216.tsv', encoding='utf-8'), delimiter='\t')}
labels = {r['run_accession']: r for r in csv.DictReader(open(RES / '공개시험_런겹침_라벨_261216.tsv', encoding='utf-8'), delimiter='\t')}
studies = {r['study_accession']: r for r in csv.DictReader(open(RES / '공개시험_런겹침_후보판정_261216.tsv', encoding='utf-8'), delimiter='\t')}
SAME_TRIAL = {'PRJNA757525': 'PRJNA757535', 'PRJEB75533': 'PRJEB75532'}


def runs_of(c):
    rid = c.get('run_id', '')
    if c['status'] == 'ok' and rid:
        return {rid}
    if c['status'] == 'ok_mixed' and rid.startswith('mixed:'):
        return set(rid[6:].split('+'))
    return set()


by = defaultdict(list)
for acc, c in cache.items():
    by[c['study']].append(c)

rows = []
for s in sorted(by, key=lambda x: (by[x][0]['층'], x)):
    cs = by[s]
    layer = cs[0]['층']
    st = Counter(c['status'].split(':')[0] for c in cs)
    with_run = [c for c in cs if runs_of(c)]
    all_runs = set().union(*[runs_of(c) for c in with_run]) if with_run else set()
    rec = {'층': layer, 'study': s, 'title': studies.get(s, {}).get('study_title', '')[:90], '받은 런': len(cs),
           '런 정보 있음': len(with_run), '서로 다른 시퀀싱 런': len(all_runs), '상태': dict(st),
           '같은 시험': SAME_TRIAL.get(s, '')}
    if layer == '가':
        lab = [(labels.get(c['run_accession'], {}).get('label', ''), c) for c in cs]
        neg = [c for l, c in lab if l == 'NEG']
        rec['음성 대조 시료'] = len(neg)
        rec['음성 대조가 쓴 런'] = len(set().union(*[runs_of(c) for c in neg])) if neg else 0
        use = [(l, c) for l, c in lab if l and l not in ('NEG', 'not applicable')]
        if not use:
            rec['판정'] = '판단 불가(라벨)'
        else:
            known = [(l, c) for l, c in use if runs_of(c)]
            if len(known) < 0.5 * len(use):
                rec['판정'] = '판단 불가(런 정보 없음)'
            else:
                R = defaultdict(set)
                for l, c in known:
                    R[l] |= runs_of(c)
                runs = set().union(*R.values())
                labs = sorted(R)
                pairs = list(itertools.combinations(labs, 2))
                sep = sum(1 for a, b in pairs if not (R[a] & R[b]))
                every = all(all(r in R[l] for l in labs) for r in runs)
                if len(runs) == 1:
                    verdict = '한 런'
                elif pairs and sep == len(pairs):
                    verdict = '갈림'
                elif every:
                    verdict = '섞임'
                else:
                    verdict = '일부 겹침'
                rec['판정'] = verdict
                rec['시점별 런'] = {l: sorted(R[l]) for l in labs}
                rec['완전히 갈린 시점 쌍'] = f'{sep}/{len(pairs)}'
                rec['라벨 있는 시료(런 정보 있음/전체)'] = f'{len(known)}/{len(use)}'
    else:
        rec['판정'] = ('판단 불가(런 정보 없음)' if len(with_run) < 0.5 * len(cs)
                       else ('한 런' if len(all_runs) == 1 else '여러 런'))
    rows.append(rec)

with open(RES / '공개시험_런겹침_판정_261216.tsv', 'w', encoding='utf-8', newline='') as f:
    keys = ['층', 'study', '같은 시험', '판정', '받은 런', '런 정보 있음', '서로 다른 시퀀싱 런', '완전히 갈린 시점 쌍',
            '라벨 있는 시료(런 정보 있음/전체)', '음성 대조 시료', '음성 대조가 쓴 런', '상태', '시점별 런', 'title']
    w = csv.DictWriter(f, fieldnames=keys, delimiter='\t', lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    for r in rows:
        w.writerow({k: (str(r[k]) if k in r else '') for k in keys})

for layer in ['가', '나', '다', '라']:
    rr = [r for r in rows if r['층'] == layer and not r['같은 시험']]
    print(f'== {layer} 층 (같은 시험 중복 뺌) {len(rr)}개:', dict(Counter(r['판정'] for r in rr)))
for r in rows:
    if r['층'] == '가':
        print(' ', r['study'], r['판정'], r.get('완전히 갈린 시점 쌍', ''), '· 런', r['서로 다른 시퀀싱 런'],
              '· NEG', r.get('음성 대조 시료', 0), '·', r.get('시점별 런', ''))
