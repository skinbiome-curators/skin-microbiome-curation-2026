import sys,re
sys.stdout.reconfigure(encoding='utf-8')
out=sys.argv[1]
# ⟨…⟩ = 줄일 때 빼는 문장
S=[
("01","Skin microbiome data check","표지. 청중을 보고 인사한 뒤 넘긴다. 팀 이름 = Team 2(01/02 밤 팀 합의 · 원페이저도 Team 2) · 인사말 = 이름 · 팀 · 하는 일 한 문장(01/02 밤 팀 합의 — 문장은 발표자가 고쳐도 됨).",
 ["Hello, I'm Soomi Jang from Team 2 — we look at how far skin-microbiome results from skincare trials can be trusted."]),
("02","A moisturiser with 'microbiome' in its name","제품 이름의 'Microbiome'을 가리킨다 → 한 번 넘겨 질문. 이 제품은 5장 연구 대상과 다르다(제품을 깎는 말 금지). 55: '싱가포르에서 판다'는 말은 하지 않는다 — 판매처 페이지를 01/03 에 열지 못해(자동 접근 403) 판매 원문이 없다 · 팀이 브라우저로 열어 확인하면 되살릴 수 있다.",
 ["Have you seen \"microbiome\" on a skincare label? This moisturiser has it right in its name.","[click] So how would you check whether your skin microbes really changed?"]),
("03","How do the microbes on our skin change?","피부 → (넘김) 미생물 확대 → (넘김) 시퀀싱.",
 ["Our skin is home to many microbes. [click] Research teams take skin samples before and after people use a product, and compare which microbes are there, and in what proportions.","[click] The technology that reads their DNA is called sequencing."]),
("04","Same machine, different runs — results can differ","원본 → (넘김) 두 장이 약 3초간 나온다 · 다 나올 때까지 쉰다 → 색 차이를 짚고 (넘김) 런 설명.",
 ["Here's one photo, printed twice on the same printer. [click] [pause] The second copy is a little paler — the ink changed.","[click] A sequencing machine reads many samples at once; each batch is called a run. If the before and after samples are read in different runs, you can't tell whether the skin changed, or the run did."]),
("05","Data from 25 people, a different product","53: 화면에서 논문 숫자 줄을 뺐다 — 숫자는 말로만(10 → 26 %). 시료 → (넘김) 런 번호 → (넘김) 질문 · 2초 쉼 → (넘김) 결론. 무처리 대조군도 없었다. 보정 방법 인용은 카드 15.",
 ["Now, a real study of a different product. The paper reports that, on average, one skin bacterium rose from about 10 to 26 percent in four weeks.","[click] In the raw data, all 25 people's before samples were read in run 242, and their four-week samples in run 243.","[click] Was it the product, or the run? [pause] [click] From this data alone, the two can't be separated."]),
("06","48 public studies","'공개 자료로 확인할 수 없음'과 '기록이 없음'을 가른다. 53: 화면에서 '기관 안 기록' 줄을 뺐다 — 줄임판에서도 말로 한다.",
 ["We then checked 48 public skin-microbiome studies ourselves. In 23 of them, the public data alone didn't show which run each sample was read in. The institutions may have internal records."]),
("07","Who decides the run assignment?","물음꼴. 앞 시험이 어떻게 배정됐는지는 모른다고 꼭 말한다. ✅ 01/02 밤 팀: 대표 B 답(E100)은 말에서만 '한 회사'로(화면에는 없음).",
 ["So who decides the run assignment? One company that runs skin trials told us it leaves that to its sequencing provider. ⟨One facility we read queues samples by the date they arrive.⟩ We don't know how the earlier trial was assigned."]),
("08","So results can speak for the product, we start with the order form","헤드라인. 실선(연구팀 → 업체)과 점선(저희 → 연구팀)을 차례로 짚는다 → (넘김) 실물 셋. 모두 계획. 55: 기록 양식에 예정 런 · 추출 · PCR 묶음 · 음성 대조 칸(런 기록 양식 A · B 와 같은 내용 · 명세판 2-12 ① · 09 괄호도 같은 범위로 · 'lab records teams keep'은 추정 — 연구팀 기록 방식 확인 전).",
 ["So we'd start at the order form. We plan to give research teams two lines to add: each person's before and after samples in the same run, and a run record for every sample. Our template adds extraction and PCR batches to the lab records teams keep, filled in by whoever does each step.","[click] After the analysis, our report would check that they were kept."]),
("09","A hypothetical order","가상이다. 업체 답 · 더 드는 값은 확인 전 — 53: 화면 회색 줄을 뺐으니 마지막 문장을 꼭 말한다.",
 ["Say a team sends out the trial we just saw: 50 before-and-after samples from 25 people, due three weeks after the last one arrives. They add our requirements to the order form. How providers will answer, and whether it costs more, we haven't confirmed."]),
("10","Before the study, review the run assignment","검은 점 = 사용 전 · 초록 점 = 사용 후. 실제 배정 → (넘김) 오른쪽 예시. 55: 보관값 말('Freezer space is cheap')은 카드 21 로만 · 방법 논문 말은 Leek 2010(묶음에 고르게) · Kim 2017(추출 키트 묶음 — 보관 뒤 한 번에 처리) 범위로.",
 ["Black dots are before use; green, after. In the real study, they went into different runs.","[click] In our example, 13 people go in the first run and 12 in the second, each person's pair together. ⟨A control group would still be needed for natural change over time.⟩","Methods papers recommend spreading groups evenly across batches, or storing samples and processing them together. We haven't found a study that tested how several weeks of storage affects skin samples."]),
("11","After the results, a check — a sample from a public trial","공개 시험 하나로 만든 견본(한국어 3쪽 보고서의 영어 요약). 실제 고객 실적으로 소개하지 않는다.",
 ["After the analysis, we'd send a report like this — a sample built from one public trial. Because every participant's before and four-week samples were read in different runs, it says there's not enough basis to read the difference as a product effect. The public data had no planned assignment table, so we couldn't compare plan and reality."]),
("12","Good services already exist — here's what we add","잘하는 것부터 인정. 경쟁사를 깎지 않는다. 16곳은 공개 페이지만 본 것. AI 줄은 화면에만.",
 ["Good services already exist: design advice on request, and marketplaces that find you a provider. But of the 16 service pages we read, none said they spread samples evenly across runs by default. ⟨We'd add that condition, and check it after the results.⟩"]),
("13","One study — how we would charge","지금 결정 (가). 55(01/03 2차 · 관점 재평가): 줄임판에서도 'Why pay' 문장을 말한다(⟨ ⟩ 를 풂 — 두 관점 모두 '왜 내나'가 말로 안 나온다고 짚음). 55: 'Why pay' = 계획한 런 · 실제 런 · 실험 묶음 · 결과를 이을 보고서(계획형 'would' · 견본 두 건은 예정 배정표가 없어 계획과 실제를 잇지 못했다 · 사내 분석과 겹치지 않는 몫 · 🔸 명세판 2-13 · K1 전). 54: 값 숫자는 말하지 않는다(01/02 밤 팀 합의 — E102 값은 화면 · 13장 말에 쓰지 않고, 물으면 카드 6 · 07장 말의 '한 회사'는 그대로) · 값은 첫 연구에서 여쭙는 데까지 · 시퀀싱비 묶기는 카드 22.",
 ["What we'd sell is the analysis report after the results, because it would link planned and actual runs, lab batches and results, and show how far the results can be trusted. The first study is free; from the second, we plan to charge per study.","⟨The order-form lines have no separate fee, and sequencing fees go directly to the provider.⟩ No one has paid yet — in the first study, we'll ask what price would make sense."]),
("14","Where we are, and what's next","55: 보고서 견본 2건(07 · PRJNA1559233 — E221). 세 단계 모두 앞으로의 계획. '아직'을 숨기지 않는다. 잣대 세 줄은 화면에만(🔸 표현 팀 확인 전).",
 ["We have no partner providers or research teams yet. First, we'd ask at least two providers whether they accept this condition, and at what price. Then a free first study with one research team, measuring usefulness, price and our time on a real study. If it meets the yardstick we agree at the start, we'd charge from study two."]),
("15","Did the skin microbes really change because of the cosmetic?","56: 화면 역할 줄 맨 앞 = 대표자 박세준(말로 읽지는 않음). 첫 질문 → (넘김) 53: 하고 싶은 일 한 줄(파트너 0 이라 현재형 'We help' 대신 'We want to help' · 원페이저 한 줄도 같은 문장 — 01/02 밤 팀) → 요청 하나(연구팀 소개). 연락처 · QR 은 화면에 없다 — 끝나고 직접 만나자고 말한다.",
 ["Did the skin microbes really change because of the cosmetic?","[click] We want to help skincare research teams keep before and after samples in the same run, and show how far results can be trusted. The first study is free — please introduce us to teams in Singapore planning a skincare trial, and come and talk to us after the session. Thank you."]),
]
WPM=110
def words(t):
    t=re.sub(r'\[[a-z]+\]','',t)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*",t))
short=lambda t: re.sub(r'⟨.*?⟩','',t)
fmt=lambda x: f"{int(x//60)}:{int(round(x%60)):02d}" if round(x%60)<60 else f"{int(x//60)+1}:00"
tot=0; tots=0; rows=[]; body=[]
for n,title,note,paras in S:
    w=sum(words(p) for p in paras); ws=sum(words(short(p)) for p in paras)
    t0=tot/WPM*60; tot+=w; tots+=ws; t1=tot/WPM*60
    rows.append((n,w,ws))
    body.append(f"## {n}　{fmt(t0)}–{fmt(t1)}　{title}\n\n> {note}\n\n"+"\n\n".join(paras)+"\n")
m=lambda wc,wpm: (lambda s:f"{s//60}분 {s%60}초")(int(round(wc/wpm*60)))
head=f"""# 56 Singapore IR pitch — English script

작성 2027-01-02 · 01/03 고침(55) · 대상: 발표자(장수미) · 2조 팀원 · 덱 = `56 싱가포르 IR 전체 발표 (영어).html` · 바탕 = 섞은 안 v2(`../섞은장구성안_v2_270102.md` 3절 — 한국어 뜻은 거기에 있다)

- **상태:** 01/02 팀 합의 = 우선 52번으로 진행 → 53번 = 같은 날 팀원 개선점 반영 → 54번 = 01/02 밤 팀 합의 반영 → **55번 = 01/03 투자자 · 대표님 관점 평가의 권고 여섯 반영(발표판 · 01/03 수미: 전부 진행)**. 51번(박세준) · 52–54번은 고치지 않았다.\n- **55 에서 바뀐 곳(01/03 · `../../../검증/독립검토_54관점평가_270103/`):** 02 'sold in Singapore' 뺌(판매 원문 못 엶) · 08 기록 양식에 예정 런 · 추출 · PCR 묶음 · 음성 대조 칸 + 보고서 칸 말 · 08 말 'Our template adds extraction and PCR batches, filled in by whoever does each step' · 10 말에서 보관값을 빼고(카드 21 로) 방법 논문 말 범위를 좁힘 · 12 Us 칸 'Same-run condition in the order form' · 13 'Why pay' = 계획한 런 · 실제 런 · 결과를 잇는 보고서 · 14 '2 sample reports' · 14 의 02 단계 'our time on a real study' · 09 기록 괄호를 08 양식과 같게 · 02 말 'Have you seen …' · 카드 10(대표자 · 운영 방식 ☐ 팀이 채움) · 21(통화) · 23(업체 기록에 더하는 것) 더함.\n- **55 2차 고침(01/03 · 관점 재평가 `../../../검증/독립검토_55관점평가_270103/`):** 화면은 그대로(판 번호 55 그대로) · 13 'Why pay'를 줄임판 말에도 · 08 말 'Our template adds extraction and PCR batches to the lab records teams keep …'(연구팀 실험 기록에 칸을 더함 · 추정 · 연구팀 기록 방식 확인 전 — 추천안 3 의 '따로 단계를 더하지 않는다'는 양식 B(시퀀싱 전에 쓰는 한 장)와 어긋나 뺌) · 카드 18 한 줄 · 23(추출 · 'planned run' 답) · 24 늦어짐 · 25 투자 · 26 반복 매출 · 27 런 효과는 시험마다 다름 · 28 자료 다루기 더함.\n- **54 에서 바뀐 곳(01/02 밤 팀 합의):** 13 값 숫자를 화면 · 말에서 뺌(대표 B 답은 말 · 카드에서만 '한 회사'로 · 화면(PDF)에는 올리지 않음) — 「Per study, price not set yet」 · 「First study free」 · 01 인사말 한 문장(마이크로바이옴을 넣음) · 팀 이름 Team 2 확정(덱 표기는 52번부터 Team 2). 07 의 '한 회사' 말은 그대로(말에서만).\n- **53 에서 바뀐 곳(01/02 · 수미 · 추천안대로):** 04 「색이 달라질 수 있다」를 두 출력물 사이에 크게 · 05 화면에서 논문 숫자 줄 · 보정 방법 인용을 뺌 · 말에서도 보정 인용 문장을 뺌(숫자는 말로 · 인용은 카드 15) · 검은 화면 질문 「Did the before–after difference…」 · 06 화면에서 '기관 안 기록' 줄을 뺌(말에 남김) · 09 「Added requirements for the order form」 · 회색 줄을 뺌(제목 'hypothetical'과 말로) · 13 분석 보고서 칸 「About KRW 1–2 million per study」 · 「Price to test」(E102 · 한 곳의 가정형 답 · 정한 값 아님 · 12/19 가격안에 시험할 값을 더함) · 첫 연구 무료 그대로 · 의뢰서 줄 「No separate fee」 · 시퀀싱비는 그대로 업체에 직접(묶기는 카드 22) · 15 하고 싶은 일 한 줄을 크게 · 요청은 작게. 회색 줄은 09 만 지웠다(나머지 출처 · 주석 줄은 남김).
- **56(01/03 · 수미 전달):** 15장 역할 줄에 대표자 — 「Sejun Park · Team lead, design & Q&A prep」을 맨 앞에(대표자 = 박세준 · 상근 1명 = 이승민 · 장수미 · 박세준은 학업과 병행). 말과 카드 내용은 55번과 같다.\n- **길이(우리 셈 · [가정] 말 속도):**
  - 전체판 {tot}단어 — 분당 110단어면 {m(tot,110)} · 분당 130단어면 {m(tot,130)}.
  - 줄임판({'⟨ ⟩'} 문장을 뺌) {tots}단어 — 분당 110단어면 {m(tots,110)}.
  - 12/18 대본 기준: 「10/10 처럼 23 % 길어져도」 7분 안에 들게 626단어 이하를 목표로 했다. 전체판이 23 % 길어지면 약 {m(tot*1.23,110)}, 줄임판은 약 {m(tots*1.23,110)}. → **첫 리허설을 타이머로 재서 6분 30초를 넘으면 줄임판으로.** 더 줄일지는 팀이 정한다.
  - 넘김 효과 · 쉼(04 인쇄 3초 · 05 2초 등)은 셈에 없다.
- **읽는 법:** `[click]` = 한 번 넘김 · `[pause]` = 쉼 · `⟨ ⟩` = 줄일 때 빼는 문장 · `>` 줄은 읽지 않는 메모.
- **뒤 장 A · B** 는 질의응답 때만 연다 — 키보드 End = B, 그다음 ← 한 번 = A. 답은 `56 질의응답 카드 (영어).md`.
- **v2 와 다른 곳(01/02):** 04 제목(「results can differ」) · 08 제목(「So results can speak for the product」) · 12 제목(「here's what we add」 — v2 6절이 '팀이 고를 때 맞춘다'로 남긴 칸) · 01 팀 표기에서 학교를 뺌('Team 2' — 12/19 '학교 표기 = 동의대학교'를 바꿈 · 수미 → 01/02 밤 팀 합의) · 11 견본은 한국어 보고서 1쪽을 영어로 옮겨 화면에 직접 넣음 · 15 연락처 · QR 없음(팀 이메일 없음).
- **보강(01/02):** 05 방법 논문 한 줄(ConQuR 2022 · E196 · 53: 카드 15 로 옮김) · 10 보관값 · 보관 영향(55: 보관값은 카드 21 로 · E216–E220 · `../../../references/1_데이터품질_측정/시료보관_비용_원문확인_20270102.md`) · 12 AI 한 줄(화면 · E07) · 13 '파는 것 = 결과 뒤 분석 보고서' · 14 잣대 세 줄(화면 · 흐름 v3 9장 🔸).

"""
tail=("\n---\n\n장별 단어 수(전체 / 줄임): "+" · ".join(f"{n} {w}/{ws}" for n,w,ws in rows)+f" · 합계 {tot}/{tots}\n\n"
 "출처: 2장 제품 = 51번 대본 끝 링크(판매 원문은 장부에 없음 · 확인 전) · 5장 = Hwang 외(2021) · ENA PRJEB44885(E93 · E94 · E201) · ConQuR 2022(E196 · 53: 카드 15) · 6장 = E104 · 7장 = E100 · E207 · 08장 = 런 기록 양식 A · B · 명세판 2-12 ① · 10장 = Leek 2010 · Kim 2017(E192 · E193) · E216(55: 보관값 E218–E220 은 카드 21) · 13장 'Why pay' = 명세판 2-13(🔸) · 14장 = E221 · 11장 = `../보고서/01 런 배정 및 품질 검토.pdf` 1쪽 · 12장 = E211 · E215 · E07 · 13장 = 12/19 가격안(현재상황 3절) · 뒤 장 B = E201.\n")
open(out,'w',encoding='utf-8').write(head+"\n".join(body)+tail)
print(tot,tots,rows)
