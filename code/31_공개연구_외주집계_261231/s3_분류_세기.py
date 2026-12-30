"""사람이 직접 가른 분류표(results/6_공개연구_외주집계/s3_분류_261231.tsv)를 읽어 층별 · 전체로 센다.

분류표 열: study · 층 · 같은 시험 · pmcid · 본문 · 시퀀싱 · 시퀀싱 곳 · 분석 · 분석 곳 · 근거 문장 · 메모 ·
  회사 저자 · 회사 돈 · 회사 근거 문장 (분류 이름은 s3a 첫머리)
'같은 시험'이 찬 줄은 다른 줄과 같은 연구라 세지 않는다(48건 = 50줄 − 2).
결과: results/6_공개연구_외주집계/s3_세기_261231.tsv · 화면에도 표로 찍음
실행: python -I s3_분류_세기.py
"""
import collections, csv, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, 'results', '6_공개연구_외주집계')
IN = os.path.join(RES, 's3_분류_261231.tsv')
OUT = os.path.join(RES, 's3_세기_261231.tsv')

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows = [r for r in csv.DictReader(open(IN, encoding='utf-8'), delimiter='\t') if not r['같은 시험'].strip()]
    out = []
    for key in ['시퀀싱', '분석']:
        for grp, sub in [('전체', rows)] + [(f'층 {c}', [r for r in rows if r['층'] == c]) for c in ['가', '나', '다', '라']]:
            c = collections.Counter(r[key] for r in sub)
            for k, v in sorted(c.items(), key=lambda x: -x[1]):
                out.append([key, grp, len(sub), k, v])
    names = collections.Counter(x.strip() for r in rows for x in r['시퀀싱 곳'].split(';') if x.strip() and r['시퀀싱'].startswith('업체'))
    print('\n시퀀싱 업체 이름(업체로 보임 포함):', dict(names))
    names = collections.Counter(x.strip() for r in rows for x in r['분석 곳'].split(';') if x.strip() and r['분석'].startswith('업체'))
    print('분석 업체 이름(도구 · 도움 · 보임 포함):', dict(names))
    co = [r for r in rows if r['회사 저자 · 회사 돈'].strip()]
    money = [r for r in co if ('자금' in r['회사 저자 · 회사 돈'] or '후원' in r['회사 저자 · 회사 돈']) and not r['회사 저자 · 회사 돈'].startswith('회사 관계')]
    auth = [r for r in co if '저자' in r['회사 저자 · 회사 돈'] and not r['회사 저자 · 회사 돈'].startswith('회사 관계')]
    print(f'\n회사 저자 · 회사 돈 칸이 찬 연구 {len(co)} · 회사 돈(자금 · 후원) {len(money)} · 회사 저자 {len(auth)} (회사 관계만인 것은 둘 다 빼고 셈)')
    print('회사 저자 연구의 층 · 시퀀싱 · 분석:')
    for r in auth:
        print('  ', r['study'], r['층'], r['회사 저자 · 회사 돈'], '|', r['시퀀싱'], '|', r['분석'], r['분석 곳'])
    read = [r for r in rows if r['시퀀싱'] not in ('논문 못 찾음', '본문 없음')]
    for label, sub in [('회사 저자 또는 회사 돈', [r for r in read if r in money or r in auth]), ('회사 저자', auth), ('회사 돈(자금 · 후원)', money)]:
        for grp, g in [('본문 읽음', sub)] + [(f'층 {c}', [r for r in sub if r['층'] == c]) for c in ['가', '나', '다', '라']]:
            n = len(read) if grp == '본문 읽음' else len([r for r in read if r['층'] == grp[-1]])
            out.append(['회사', grp, n, label, len(g)])
        for k, v in sorted(collections.Counter(r['분석'] for r in sub).items(), key=lambda x: -x[1]):
            out.append(['회사 · 분석', label, len(sub), k, v])
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t'); w.writerow(['무엇', '묶음', '연구 수', '분류', '건수']); w.writerows(out)
    for r in out:
        print('\t'.join(map(str, r)))

if __name__ == '__main__':
    main()
