#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
32 · s4 — 보고서 2호(PRJNA1559233) HTML → PDF 3쪽 (2027-01-02 · 작업일 실측 7–8단계)

꼴: 견본 보고서 `사업계획/해외제안/보고서/01 런 배정 및 품질 검토.pdf`(3쪽)와 같은 칸
  1쪽: 머리 표 · 검토 결과 세 줄 · 표 1 · 그림 1 · 추가 확인이 필요한 자료 · 연구팀 확인 요청 · 자료 출처
  2쪽: 그림 2(PCoA) · 표 2(PERMANOVA) · 표 3(핵심 균 · 원 논문 칸) · 인용할 수 있는 문안
  3쪽: 부록 A 시료별 런 기록
입력: results/7_작업일실측_PRJNA1559233/ 의 s1 · s2 · s3 결과 · 글(결과를 본 뒤 사람이 고른 문장)은 TEXT 에
출력: 같은 폴더 `02 런 배정 및 품질 검토_PRJNA1559233.html` · `.pdf` · `02 시료별 런 기록_PRJNA1559233.tsv`
"""
import base64, csv, json, os, subprocess, sys, pathlib
import pandas as pd
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.environ.get('S32_OUT') or os.path.join(ROOT, 'results', '7_작업일실측_PRJNA1559233')   # S32_OUT = 시험용 폴더
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
TPS = ['D0', 'D14', 'D28']; TPN = {'D0': '사용 전', 'D14': '14일', 'D28': '28일'}
TEXT = json.load(open(os.path.join(os.path.dirname(__file__), 's4_글.json'), encoding='utf-8'))


def img(fn):
    return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(OUT, fn), 'rb').read()).decode()


def main():
    s1 = json.load(open(os.path.join(OUT, 's1_요약.json'), encoding='utf-8'))
    s3 = json.load(open(os.path.join(OUT, 's3_결과.json'), encoding='utf-8'))
    meta = pd.read_csv(os.path.join(OUT, '시료별_런기록.tsv'), sep='\t')
    trk = pd.read_csv(os.path.join(OUT, 'dada2_거르기.tsv'), sep='\t').set_index('ENA_런')
    meta['리드'] = meta['ENA_런'].map(trk['키메라뒤'])
    fcs = sorted({fc for c in meta['조합'] for fc in c.split('+')}, key=lambda f: -sum(f in c for c in meta['조합']))
    code = {fc: chr(65 + i) for i, fc in enumerate(fcs)}
    meta['조합코드'] = meta['조합'].map(lambda c: '+'.join(code[f] for f in c.split('+')))
    # 표 1
    t1 = []
    for t in TPS:
        m = meta[meta['시점'] == t]; vc = m['조합코드'].value_counts()
        t1.append(f"<tr><th>{TPN[t]}</th><td>{len(m)}</td><td class=l>{' · '.join(f'{k} ({v})' for k, v in vc.items())}</td>"
                  f"<td>{m['리드'].mean():,.0f}</td><td>{m['리드'].min():,}–{m['리드'].max():,}</td><td>{m['리드'].sum():,}</td></tr>")
    legend = ' · '.join(f'{code[f]} = {f}' for f in fcs)
    # 표 2
    def row(name, r, subj=True):
        tm = r['time']; sj = r.get('subject')
        return (f"<tr><td class=l>{name}</td><td><b>{tm['R2']*100:.1f}%</b></td><td>{sj['R2']*100:.1f}%</td>"
                f"<td>{tm['F']:.2f}</td><td>{tm['p']:.4f}</td></tr>")
    one, two = s3['①_전체'], s3['②_같은플로셀_참여자']
    t2 = row(f"Bray–Curtis, 전체 {s3['참여자']}명", one['BC']) + row(f"Bray–Curtis, 세 시점 모두 플로셀 A 인 {two['n']}명", two['BC']) + \
         row(f"Aitchison, 전체 {s3['참여자']}명", one['Aitchison']) + row(f"Aitchison, 세 시점 모두 플로셀 A 인 {two['n']}명", two['Aitchison'])
    d28 = s3['③_D28_플로셀']
    # 표 3
    core = pd.DataFrame(s3['⑤_핵심균_비율_퍼센트'])
    t3 = ''
    for genus in core['속'].unique():
        for _, r in core[core['속'] == genus].iterrows():
            t3 += (f"<tr><td class=l><i>{genus}</i></td><td class=l>{r['범위']}</td><td>{r['D0']:.2f}%</td><td>{r['D14']:.2f}%</td>"
                   f"<td>{r['D28']:.2f}%</td><td>{r['차_28일_사용전']:+.2f}%p</td></tr>")
    # 부록
    subj = sorted(meta['참여자'].unique())
    app = ''
    for s in subj:
        cells = ''
        for t in TPS:
            r = meta[(meta['참여자'] == s) & (meta['시점'] == t)].iloc[0]
            hl = ' class=hl' if r['조합코드'] != 'A' else ''
            cells += f"<td>{r['ENA_런']}</td><td{hl}>{r['조합코드']}</td><td>{int(r['리드']):,}</td>"
        app += f"<tr><th>{s}</th>{cells}</tr>"
    meta[['연구번호', '참여자', '시점', '시료이름', 'ENA_런', 'ENA_시료', '메타데이터_장비', '조합', '조합코드', '플로셀별_읽기', '읽기수', '리드']].rename(
        columns={'읽기수': '공개본_읽기수', '리드': '거른뒤_키메라뒤_리드수', '조합': '플로셀_조합'}).to_csv(
        os.path.join(OUT, '02 시료별 런 기록_PRJNA1559233.tsv'), sep='\t', index=False)
    T = TEXT
    head = f"""<header><b>우리를놓아조</b><span>공개 자료 재분석 견본 2 &nbsp;/&nbsp; PRJNA1559233 &nbsp;/&nbsp; Rev. 1.0</span></header>"""
    foot = lambda n: f"<footer><span>보고서 2호 &nbsp;|&nbsp; 시퀀싱 런 배정 및 품질 검토</span><span>{T['작성일']}</span><b>{n} / 3</b></footer>"
    html = f"""<!doctype html><html lang=ko><meta charset=utf-8><title>시퀀싱 런 배정 및 품질 검토 보고서 · PRJNA1559233</title><style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font:9.4pt/1.45 'Malgun Gothic',sans-serif;color:#1d1d1f}}
.page{{width:210mm;height:297mm;padding:11mm 14mm 11mm;position:relative;break-after:page;overflow:hidden}}
header{{display:flex;justify-content:space-between;border-bottom:1.6pt solid #1e5b43;padding-bottom:2mm;font-size:8.6pt}}header b{{color:#1e5b43;font-size:10pt}}header span{{color:#666}}
footer{{position:absolute;left:15mm;right:15mm;bottom:9mm;display:flex;justify-content:space-between;border-top:.6pt solid #bbb;padding-top:1.6mm;font-size:7.8pt;color:#666}}footer b{{color:#1d1d1f}}
h1{{font-size:18pt;margin-top:4.5mm;letter-spacing:-.02em}}.sub{{display:flex;justify-content:space-between;color:#555;font-size:9.6pt;margin-top:1mm}}
h2{{font-size:10.6pt;color:#1e5b43;margin:3.6mm 0 1.2mm;display:flex;justify-content:space-between;align-items:baseline}}h2 small{{font-size:8pt;color:#666;font-weight:400}}
table{{width:100%;border-collapse:collapse;font-size:8.2pt}}th,td{{padding:1mm 1.8mm;border-bottom:.5pt solid #d6d6d6;text-align:right}}.l{{text-align:left}}
thead th{{border-bottom:1pt solid #1d1d1f;background:#f3f5f4;text-align:right}}thead th.l{{text-align:left}}tbody th{{text-align:center}}
.info{{margin-top:3mm}}.info td,.info th{{font-size:7.9pt}}.info td,.info th{{text-align:left}}.info th{{background:#f3f5f4;width:19mm;font-weight:700}}
.res p{{margin:.6mm 0}}.res .lead{{font-weight:700}}.note{{font-size:7.6pt;color:#555;margin-top:1mm;line-height:1.4}}
.need td{{text-align:left;vertical-align:top;font-size:7.9pt}}.need th{{width:28mm;text-align:left;font-weight:700;font-size:7.9pt}}
.fig{{width:100%;display:block;margin-top:1mm}}.fig1{{width:100%;height:auto;max-height:40mm;object-fit:contain}}.two img{{max-height:54mm;object-fit:contain}}.two{{display:grid;grid-template-columns:1.05fr 1fr;gap:6mm;align-items:start}}
.quote{{background:#f3f5f4;border-left:3pt solid #1e5b43;padding:2.6mm 3.4mm;margin-top:1.6mm}}
.app td,.app th{{padding:.7mm 1.4mm;font-size:7.6pt;text-align:center}}.app td.hl{{color:#c0392b;font-weight:700}}.app thead th{{text-align:center}}
</style>
<section class=page>{head}
<h1>시퀀싱 런 배정 및 품질 검토 보고서</h1><div class=sub><span>{T['부제']}</span><span>작성일 &nbsp; {T['작성일']}</span></div>
<table class=info><tr><th>검토 대상</th><td>{T['검토대상']}</td><th>분석 항목</th><td>{T['분석항목']}</td></tr>
<tr><th>자료 번호</th><td>ENA / SRA PRJNA1559233</td><th>장비 ID</th><td>{T['장비']}</td></tr>
<tr><th>비교 시점</th><td>사용 전(D0) · 14일(D14) · 28일(D28)</td><th>대조군</th><td>{T['대조군']}</td></tr></table>
<h2>검토 결과 <small>판정: {s1['판정']}</small></h2><div class=res><p class=lead>{T['결과1']}</p><p>{T['결과2']}</p><p>{T['결과3']}</p></div>
<h2>표 1. &nbsp;채취 시점별 런(플로셀) 배정 및 리드 수 <small>시료당 리드 수는 거른 뒤 · 키메라 제거 뒤 기준</small></h2>
<table><thead><tr><th class=l>시점</th><th>시료 수</th><th class=l>플로셀 (시료 수)</th><th>평균</th><th>최솟값–최댓값</th><th>합계</th></tr></thead><tbody>{''.join(t1)}</tbody></table>
<p class=note>{legend} · 두 플로셀에 나뉘어 읽힌 시료 {s1['여러_플로셀에_나뉜_시료']}개(예: A+D) · 시료 93개 모두 읽기 머리줄에서 플로셀 확인</p>
<h2>그림 1. &nbsp;시료별 리드 수 분포 <small>점은 시료 한 개, 검은 세로선은 중앙값</small></h2><img class='fig fig1' src="{img('그림1_리드수.png')}">
<h2>추가 확인이 필요한 자료</h2><table class=need>{''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in T['추가확인'])}</table>
<p class=note style="margin-top:2.4mm"><b>연구팀 확인 요청</b> &nbsp; {T['확인요청']}</p>
<p class=note><b>자료 출처</b> &nbsp; {T['출처']}</p>{foot(1)}</section>
<section class=page>{head}
<h1>군집 분석 및 결과 해석</h1><div class=sub><span>참여자 {s3['참여자']}명에게서 3회씩 채취한 얼굴 피부 시료 {s3['시료']}개를 분석에 포함했습니다.</span></div>
<h2>그림 2. &nbsp;채취 시점에 따른 미생물 군집 분포 <small>Bray–Curtis · PCoA · 채운 점 = 플로셀 A 만, 빈 점 = 그 밖(A+D 포함)</small></h2>
<div class=two><img class=fig src="{img('그림2_PCoA.png')}"><div><p>{T['그림2_글']}</p></div></div>
<h2>표 2. &nbsp;분석 조건에 따른 설명력 비교 <small>PERMANOVA · 참여자 + 시점 · 참여자 안에서 시점 라벨을 9,999번 섞음</small></h2>
<table><thead><tr><th class=l>분석 조건</th><th>시점 R²</th><th>참여자 R²</th><th>시점 F값</th><th>시점 p값</th></tr></thead><tbody>{t2}</tbody></table>
<p class=note>28일 시료 {d28['FL100001502만']+d28['다른플로셀']}개 안에서 플로셀 A 만({d28['FL100001502만']}개) ↔ 그 밖({d28['다른플로셀']}개 · 두 플로셀에 나뉜 A+D 1개 포함): Bray–Curtis R² {d28['BC']['R2']*100:.1f}% (p {d28['BC']['p']:.4f}) · Aitchison R² {d28['Aitchison']['R2']*100:.1f}% (p {d28['Aitchison']['p']:.4f}) — 참여자가 달라 개인 차이가 섞입니다 · ω²(시점, 전체 → 11명): Bray–Curtis {one['BC']['time']['omega2']*100:.1f} → {two['BC']['time']['omega2']*100:.1f} % · Aitchison {one['Aitchison']['time']['omega2']*100:.1f} → {two['Aitchison']['time']['omega2']*100:.1f} %.</p>
<div class=res style="margin-top:1.6mm"><p class=lead>{T['표2_글1']}</p><p>{T['표2_글2']}</p></div>
<h2>표 3. &nbsp;주요 속의 시점별 평균 상대비율 <small>시료별 상대비율의 산술평균</small></h2>
<table><thead><tr><th class=l>속</th><th class=l>범위</th><th>사용 전</th><th>14일</th><th>28일</th><th>28일 − 사용 전</th></tr></thead><tbody>{t3}
<tr><td class=l>원 논문</td><td class=l colspan=5>찾지 못함 — 공개 자료와 견줄 논문 값이 없습니다</td></tr></tbody></table>
<p class=note>{T['표3_주']}</p>
<h2>연구 결과에 인용할 수 있는 문안</h2><div class=quote>{T['인용']}</div>{foot(2)}</section>
<section class=page>{head}
<h1>부록 A. &nbsp;시료별 런 기록</h1><div class=sub><span>플로셀 코드: {legend} &nbsp;/&nbsp; 리드 수는 거른 뒤 · 키메라 제거 뒤 기준 &nbsp;/&nbsp; 빨간 글씨 = 플로셀 A 만이 아닌 시료</span></div>
<table class=app style="margin-top:4mm"><thead><tr><th rowspan=2>참여자</th>{''.join(f'<th colspan=3>{TPN[t]} ({t})</th>' for t in TPS)}</tr>
<tr>{'<th>ENA 번호</th><th>플로셀</th><th>리드 수</th>' * 3}</tr></thead><tbody>{app}</tbody></table>
<p class=note style="margin-top:3mm">{T['부록_주']}</p>{foot(3)}</section></html>"""
    hp = os.path.join(OUT, '02 런 배정 및 품질 검토_PRJNA1559233.html')
    open(hp, 'w', encoding='utf-8').write(html)
    pdf = hp[:-5] + '.pdf'
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', pathlib.Path(hp).as_uri()],
                   capture_output=True, timeout=180)
    print('ok', os.path.exists(pdf))


if __name__ == '__main__':
    main()
