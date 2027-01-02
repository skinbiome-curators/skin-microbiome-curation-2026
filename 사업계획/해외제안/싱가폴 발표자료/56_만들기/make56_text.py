"""56번 대본 · 카드 = 55번 대본 코드 · 카드 + 머리만 56 으로(01/03 · 15장 역할 줄에 대표자).
쓰는 법: python make56_text.py  (이 폴더의 한 단계 위에서 돌림: 55_만들기/script55.py 와 '55 질의응답 카드 (영어).md' 를 읽음)"""
import sys, re, subprocess
sys.stdout.reconfigure(encoding='utf-8')
s = open('55_만들기/script55.py', encoding='utf-8').read()
def one(t, a, b):
    assert t.count(a) == 1, (a[:60], t.count(a)); return t.replace(a, b)
s = one(s, 'head=f"""# 55 Singapore IR pitch — English script', 'head=f"""# 56 Singapore IR pitch — English script')
s = one(s, "덱 = `55 싱가포르 IR 전체 발표 (영어).html`", "덱 = `56 싱가포르 IR 전체 발표 (영어).html`")
s = one(s, "답은 `55 질의응답 카드 (영어).md`.", "답은 `56 질의응답 카드 (영어).md`.")
s = one(s, "- **길이(우리 셈 · [가정] 말 속도):**", "- **56(01/03 · 수미 전달):** 15장 역할 줄에 대표자 — 「Sejun Park · Team lead, design & Q&A prep」을 맨 앞에(대표자 = 박세준 · 상근 1명 = 이승민 · 장수미 · 박세준은 학업과 병행). 말과 카드 내용은 55번과 같다.\\n- **길이(우리 셈 · [가정] 말 속도):**")
s = one(s, '("15","Did the skin microbes really change because of the cosmetic?","첫 질문', '("15","Did the skin microbes really change because of the cosmetic?","56: 화면 역할 줄 맨 앞 = 대표자 박세준(말로 읽지는 않음). 첫 질문')
open('56_만들기/script56.py', 'w', encoding='utf-8', newline='\n').write(s)
subprocess.run([sys.executable, '56_만들기/script56.py', '56 싱가포르 IR 대본 (영어).md'], check=True)
k = open('55 질의응답 카드 (영어).md', encoding='utf-8').read()
k = one(k, "# 55 Singapore IR pitch — Q&A cards (English)", "# 56 Singapore IR pitch — Q&A cards (English)")
k = one(k, "덱 = `55 싱가포르 IR 전체 발표 (영어).html`", "덱 = `56 싱가포르 IR 전체 발표 (영어).html`")
k = re.sub(r"(\n- \*\*55 2차 고침)", "\n- **56(01/03):** 카드 내용은 55번과 같다 · 덱 15장 역할 줄에 대표자(박세준)를 넣어 판 번호만 56.\\1", k, count=1)
open('56 질의응답 카드 (영어).md', 'w', encoding='utf-8', newline='\n').write(k)
print('ok')
