import sys,re
sys.stdout.reconfigure(encoding='utf-8')
out=sys.argv[1]
S=[
("01","Skin microbiome data check","표지. 청중을 보고 인사한 뒤 넘긴다.",
 ["Hello, I'm Soomi Jang from Team 2."]),
("02","A moisturiser sold in Singapore","제품 이름의 'Microbiome'을 가리킨다 → 한 번 넘겨 질문. 이 제품은 5장 연구 대상과 다르다(제품을 깎는 말 금지).",
 ["This is a moisturiser sold in Singapore. Its name says \"microbiome\".","[click] So how would you check whether the microbes on your skin really changed?"]),
("03","How do the microbes on our skin change?","피부 → (넘김) 미생물 확대 → (넘김) 시퀀싱.",
 ["Our skin is home to many microbes. [click] Research teams take skin samples before and after people use a product, and compare which microbes are there, and in what proportions.","[click] The technology that reads the microbes' DNA is called sequencing."]),
("04","Print the same photo twice?","원본 → (넘김) 두 장이 약 3초간 나온다 → 색 차이를 짚고 (넘김) 런 설명.",
 ["Here's the same photo, printed twice on the same printer. [click] The second copy is a little paler — the ink changed.","[click] A sequencing machine reads many samples at once. One batch is called a run. Even on the same machine, conditions can differ from run to run. If the before samples get fresh ink and the after samples get worn ink, you can't tell whether the skin changed or the ink did."]),
("05","Data from 25 people, a different product","평균 비율(논문값) → (넘김) 런 번호 → (넘김) 질문 · 2초 쉼 → (넘김) 결론. 무처리 대조군도 없었다.",
 ["Now, a real study of a different product. On average, one skin bacterium rose from about 10 to 26 percent in four weeks.","[click] We opened the raw data. For all 25 people, the before samples were read in run 242, and the four-week samples in run 243.","[click] Was it the product, or the run? [pause] [click] From this data alone, the two could not be separated."]),
("06","48 public studies","'공개 자료로 확인할 수 없음'과 '기록이 없음'을 가른다.",
 ["We then checked 48 public skin-microbiome studies ourselves. In 23 of them, the public data alone didn't show which run each sample was read in. The institutions may have internal records."]),
("07","Who decides the run assignment?","물음꼴. 앞 시험이 어떻게 배정됐는지는 모른다고 꼭 말한다. ☐ 대표 B 답(E100)을 발표 말에 쓸지 팀 확인.",
 ["So who decides the run assignment? One company that runs skin trials told us it leaves that to its sequencing provider. Some facilities simply queue samples in the order they arrive. We don't know how the earlier trial was assigned."]),
("08","We start with the order form","헤드라인. 실선(연구팀 → 업체)과 점선(저희 → 연구팀)을 차례로 짚는다 → (넘김) 실물 셋. 모두 계획.",
 ["So we want the condition in place from the moment a study is ordered. We'll give research teams wording for their order form: each person's before and after samples in the same run, and a run record for every sample.","[click] After the analysis, we plan to check it was kept."]),
("09","A hypothetical order","가상이다. 업체 답 · 더 드는 값은 확인 전.",
 ["Say a team sends out the trial we just saw: 50 samples from 25 people, results due three weeks after the last sample arrives. They add our two lines to the order form. How providers will answer, and whether it costs more, we haven't confirmed yet."]),
("10","Before the study, review the run assignment","검은 점 = 사용 전 · 초록 점 = 사용 후. 실제 배정 → (넘김) 오른쪽 예시.",
 ["Black dots are before-use samples; green, after-use. In the real study, they went into different runs.","[click] On the right is our example: 13 people in the first run, 12 in the second. Each stacked pair is one person, so before and after share a run. To separate natural change over time, you'd also need a control group.","To share a run, the before samples are stored and sent later with the rest. We haven't yet checked what storage costs."]),
("11","After the results, a check","공개 시험 하나로 만든 견본(한국어 3쪽 보고서의 영어 요약). 실제 고객 실적으로 소개하지 않는다.",
 ["After the analysis, we'd send a report like this — a sample built from one public trial. It notes that every participant's before and four-week samples were read in different runs, so there's not enough basis to read the difference as a product effect. There was no planned assignment table, so we couldn't compare plan and reality."]),
("12","Good services already exist","잘하는 것부터 인정. 경쟁사를 깎지 않는다. 16곳은 공개 페이지만 본 것.",
 ["Good services already exist. Some providers and facilities give design advice on request, and marketplaces help you find a provider. But of the 16 service pages we read, none said they split runs evenly by default. We'd add that condition, and check it after the results."]),
("13","One study — how we would charge","지금 결정 (가). 값 숫자는 말하지 않는다 — 첫 연구에서 여쭙는 데까지.",
 ["Adding the condition before ordering is free. The analysis report after the results is free for the first study; from the second, we plan to charge per study — because it does the analysis and states how far the results can be trusted.","No one has paid yet. Sequencing fees go directly to the provider, and we'll ask for a price in the first study."]),
("14","Where we are, and what's next","세 단계 모두 앞으로의 계획. '아직'을 숨기지 않는다.",
 ["We have no partner providers or research teams yet. First, we'll ask at least two providers whether they accept this condition, and at what price. Then a free first study with one research team, measuring usefulness, price, and our time per study. We'll agree on the yardstick before we start; if it's met, we charge from study two."]),
("15","Did the skin microbes really change because of the cosmetic?","첫 질문 → (넘김) 요청 한 줄. 요청은 하나(연구팀 소개).",
 ["Did the skin microbes really change because of the cosmetic?","[click] We'd like to run a first study, free, with a research team that wants to answer this question. Please introduce us to teams in Singapore planning a skin-effect trial. Thank you."]),
]
WPM=110
def words(t):
    t=re.sub(r'\[[a-z]+\]','',t)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*",t))
tot=0; rows=[]; body=[]
for n,title,note,paras in S:
    w=sum(words(p) for p in paras)
    t0=tot/WPM*60; tot+=w; t1=tot/WPM*60
    f=lambda x:f"{int(x//60)}:{int(round(x%60)):02d}" if round(x%60)<60 else f"{int(x//60)+1}:00"
    rows.append((n,w,f(t0),f(t1)))
    body.append(f"## {n}　{f(t0)}–{f(t1)}　{title}\n\n> {note}\n\n"+"\n\n".join(paras)+"\n")
sec=tot/WPM*60; sec130=tot/130*60
head=f"""# 52 Singapore IR pitch — English script

작성 2027-01-02 · 대상: 발표자(장수미) · 2조 팀원 · 덱 = `52 싱가포르 IR 전체 발표 (영어).html` · 바탕 = 섞은 안 v2(`../섞은장구성안_v2_270102.md` 3절 — 한국어 뜻은 거기에 있다)

- **상태:** 🔸 작업 기준 최종안(01/02 수미) · 팀 합의 전. 51번(박세준)은 고치지 않았다.
- **길이:** 말 {tot}단어 · 분당 110단어면 약 {int(sec//60)}분 {int(round(sec%60))}초 · 분당 130단어면 약 {int(sec130//60)}분 {int(round(sec130%60))}초 — [가정] 말 속도(12/18 대본과 같은 110 기준) · 애니메이션 · 쉼이 10–15초쯤 더 든다(추정) · 리허설에서 잰다.
- **읽는 법:** `[click]` = 한 번 넘김 · `[pause]` = 2초 쉼 · `>` 줄은 읽지 않는 메모.
- **뒤 장 A · B** 는 질의응답 때만 연다(키보드 End). 답은 `52 질의응답 카드 (영어).md`.

"""
open(out,'w',encoding='utf-8').write(head+"\n".join(body)+"\n---\n\n장별 단어 수: "+" · ".join(f"{n} {w}" for n,w,_,_ in rows)+f" · 합계 {tot}\n\n출처: 2장 제품 = 51번 대본 끝 링크(판매 원문은 장부에 없음 · 확인 전) · 5장 = Hwang 외(2021) · ENA PRJEB44885(E93 · E94) · 6장 = E104 · 7장 = E100 · E207 · 10장 = E193 · 11장 = `../보고서/01 런 배정 및 품질 검토.pdf` 1쪽 · 12장 = E211 · E215 · 13장 = 12/19 가격안(현재상황 3절) · 뒤 장 B = E201.\n")
print(tot, round(sec), rows)
