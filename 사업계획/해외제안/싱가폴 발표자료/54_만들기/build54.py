"""54번 = 53번 + 01/02 밤 팀 합의.
쓰는 법: python build54.py "<53 html>" "<54 html>"
바뀌는 장: 13(값 숫자를 화면에서 뺌 — 대표 B 답은 화면에 올리지 않음 · 값은 첫 파트너와)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def one(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


one('<h3>Analysis report</h3><b>About KRW 1–2 million<br>per study</b><em class=first>Price to test · first study free</em></article>',
    '<h3>Analysis report</h3><b>Per study,<br>price not set yet</b><em class=first>First study free</em></article>')
one('<small>From one Korean company’s hypothetical answer · not a set price · no one has paid yet · we’ll ask the first partner what price makes sense</small>',
    '<small>No one has paid yet · in the first study, we’ll ask what price would make sense</small>')
one('\n</style><main>', '\n/* 54 */\n#price article.paid b{font-size:27px;margin-top:18px}\n</style><main>')
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
