"""56번 = 55번 + 15장 역할 줄에 대표자(01/03 수미 전달: 대표자 = 박세준).
쓰는 법: python build56.py "<55 html>" "<56 html>"
바뀌는 장: 15 (나머지는 55번 그대로)"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def one(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


one('<div class=roles><span>Soomi Jang · Presenter, evidence &amp; business plan</span><span>Seungmin Lee · Business-plan review</span><span>Sejun Park · Design &amp; Q&amp;A prep</span></div></footer>',
    '<div class=roles><span>Sejun Park · Team lead, design &amp; Q&amp;A prep</span><span>Soomi Jang · Presenter, evidence &amp; business plan</span><span>Seungmin Lee · Business-plan review</span></div></footer>')
one('\n</style><main>', '\n/* 56 */\n#closing .roles{gap:28px}\n#closing .roles span{font-size:20px}\n</style><main>')
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
