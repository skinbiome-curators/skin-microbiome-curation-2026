"""53번 = 52번 + 01/02 팀원 개선점(한국어로 옮긴 판에 준 의견)을 영어판에 반영.
쓰는 법: python build53.py "<52 html>" "<53 html>"
바뀌는 장: 04 · 05 · 06 · 09 · 13 · 15 (나머지는 52번 그대로)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def one(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


# 04 — 「색이 달라질 수 있다」를 두 출력물 사이에 크게
one('<p>Colours can shift with the state of the ink and nozzles.</p></div>',
    '<p class=shift>Colours can <mark>shift</mark><br>with the state of<br>the ink and nozzles</p></div>')

# 05 — 논문 숫자 줄 · 보정 방법 인용을 화면에서 뺌(말 · 질의응답 카드 15 로)
one('<p class=lead>In the paper, the average share of one skin bacterium, <i>Cutibacterium</i>, rose from 10.01% to 26.41%.</p>\n', '')
one('<small>Average relative abundance: Hwang et al. (2021) · Run assignment: our reanalysis of ENA PRJEB44885 · Week 0 vs week 4</small>',
    '<small>Study: Hwang et al. (2021) · Run assignment: our reanalysis of ENA PRJEB44885 · Week 0 vs week 4</small>')
one('<p class=cite>Correction methods “cannot work if batch completely confounds the key variable” — Ling et al. 2022 (ConQuR)</p>', '')

one('<h2>Did this change come from<br>the <em>cosmetic</em>,<br>or from the <em>run</em>?</h2>',
    '<h2>Did the before–after difference<br>come from the <em>cosmetic</em>,<br>or from the <em>run</em>?</h2>')

# 06 — 「기관 안에 기록이 있을 수 있다」를 화면에서 뺌(제목이 '공개 자료로는'으로 범위를 지킴 · 말에 남김)
one('<small>The institutions may hold internal records · Our review of public files, December 2026</small>',
    '<small>Our review of public files, December 2026</small>')

# 09 — 워딩 · 회색 줄(가상 · 확인 전)은 제목 「A hypothetical order」와 말로
one('<h3>Two lines the team adds to the order form</h3>', '<h3>Added requirements for the order form</h3>')
one('<p class=tag2>Hypothetical · providers’ answers and any extra cost: not yet confirmed</p>', '')

# 13 — 값 범위를 '계획'으로 · 첫 연구 무료는 남김 · 시퀀싱비는 그대로 업체에 직접
one('<h3>Order-form lines</h3><b>Free</b></article>', '<h3>Order-form lines</h3><b>No separate fee</b></article>')
one('<h3>Analysis report</h3><b>First study free,<br>then per study (plan)</b></article>',
    '<h3>Analysis report</h3><b>About KRW 1–2 million<br>per study</b><em class=first>Price to test · first study free</em></article>')
one('<small>No one has paid yet · in the first study, we’ll ask what price would make sense</small>',
    '<small>From one Korean company’s hypothetical answer · not a set price · no one has paid yet · we’ll ask the first partner what price makes sense</small>')

# 15 — 가치 한 줄을 크게 · 요청은 작게 남김(원페이저 한 줄과 같은 뜻)
one('<p>We’d like to run a research team’s first study with them, free.<br>Please introduce us to teams in Singapore planning a skin-effect trial.</p>',
    '<p><b>We want to help skincare research teams keep before and after samples in the same run — and show how far results can be trusted.</b>'
    '<span class=ask>First study free · please introduce us to teams in Singapore planning a skincare trial.</span></p>')

CSS = r'''
/* 53 · 01/02 팀원 개선점 */
#analogy .press p.shift{bottom:auto;top:402px;left:50%;width:430px;margin-left:-215px;font-size:31px;font-weight:720;line-height:1.32;color:#1d1d1f}
#analogy .press p.shift mark{padding:0 6px}
#case .grid{margin-top:34px}
#price article{height:284px}
#price article.paid b{margin-top:22px}
#price .first{display:block;font-style:normal;font-size:23px;font-weight:680;color:#1f7a0f;margin-top:12px}
#closing p b{display:block;font-size:35px;line-height:1.42;color:#fff;font-weight:720;max-width:1160px;margin:0 auto}
#closing p .ask{display:block;margin-top:28px;font-size:25px;color:#c9c9ce}
'''
one('\n</style><main>', CSS + '\n</style><main>')
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
