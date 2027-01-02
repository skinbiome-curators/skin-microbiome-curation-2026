"""55번 = 54번 + 01/03 투자자 · 대표님 관점 평가의 권고 여섯(수미: 전부 진행).
쓰는 법: python build55.py "<54 html>" "<55 html>"
바뀌는 장: 02 · 08 · 12 · 13 · 14 (10장 말 · 카드 10 · 21 · 23 은 대본 · 카드에서)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def one(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


# 02 — 판매 원문을 확인하지 못함(01/03 판매처 페이지 403) → 'sold in Singapore' 뺌
one('<span>A moisturiser sold in Singapore</span>', '<span>A moisturiser with ‘microbiome’ in its name</span>')
one('<small>Retailer listing: watsons.com.sg · not the product in the study that follows</small>',
    '<small>Product image: glovida.com · not the product in the study that follows</small>')

# 08 — 기록 양식에 나중에 되살릴 수 없는 칸(예정 런 · 추출 · PCR 묶음 · 음성 대조) — 런 기록 양식 A · B 와 같은 칸
one('<table class=mini><tr><th>Sample</th><th>Run</th><th>Flow cell</th><th>Date</th></tr><tr><td>S01, week 0</td><td>…</td><td>…</td><td>…</td></tr><tr><td>S01, week 4</td><td>…</td><td>…</td><td>…</td></tr></table>',
    '<table class=mini><tr><th>Sample</th><th>Planned run</th><th>Actual run</th><th>Extraction batch</th><th>PCR batch</th></tr>'
    '<tr><td>S01 wk 0</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>'
    '<tr><td>S01 wk 4</td><td>…</td><td>…</td><td>…</td><td>…</td></tr>'
    '<tr><td>Blank control</td><td>…</td><td>…</td><td>…</td><td>…</td></tr></table>')

one('<article><b>Report after results</b><p>Which run each sample was read in, and how far the results can be trusted. Paid from study two (plan).</p></article>',
    '<article><b>Report after results</b><p>Planned vs actual runs, linked to the results — and how far the results can be trusted. Paid from study two (plan).</p></article>')

# 09 — 기록 범위를 08 양식과 같게
one('(run number · flow cell · date)', '(planned and actual run · extraction and PCR batch)')

# 12 — Us 칸: 같은 런에 넣는 것은 업체 · 우리 몫은 조건
one('<p>Before &amp; after in the same run<br>+ analysis report after results</p>',
    '<p>Same-run condition<br>in the order form<br>+ analysis report after results</p>')

# 13 — 'Why pay': 사내 분석과 겹치지 않는 몫
one('<p class=why>Why pay: the report does the analysis and states how far the results can be trusted.</p>',
    '<p class=why>Why pay: the report would link planned and actual runs, lab batches and results —<br>and show how far the results can be trusted.</p>')

# 14 — 사실(보고서 2호) · 02 단계
one('48 public studies checked · 1 sample report</p>', '48 public studies checked · 2 sample reports</p>')
one('Measure usefulness, price<br>and our time per study', 'Measure usefulness, price<br>and our time on a real study')

CSS = '''
/* 55 */
#headline .mini th,#headline .mini td{font-size:13px;padding:2px 4px;line-height:1.15}
#headline .mini td:first-child{white-space:nowrap}
#headline .things{margin-top:26px}
#headline .things article{height:192px}
#different article.ours p{font-size:20px;line-height:1.4}
#price .why{margin-top:32px;line-height:1.4}
'''
one('\n</style><main>', CSS + '\n</style><main>')
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
