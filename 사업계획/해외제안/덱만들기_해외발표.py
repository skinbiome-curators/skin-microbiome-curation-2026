# -*- coding: utf-8 -*-
"""해외 발표 덱(HTML 한 파일) 만들기 — 싱가포르 사업 피칭 9장(v2 덱 · 대본 v3).

    python -I 덱만들기_해외발표.py [출력파일이름]            # 영어 덱(발표용)
    python -I 덱만들기_해외발표.py [출력파일이름] --ko       # 한국어 덱(팀원 이해용 · 노트 = 한국어 번역)
    python -I 덱만들기_해외발표.py [출력파일이름] --lite     # 학술 예비 축소판(--ko 와 함께 써도 됨)
    python -I 덱만들기_해외발표.py [출력파일이름] --pitch    # 피칭판(예비 장 = Ref1 · Ref2 만 · --ko 와 함께 써도 됨)

노트 = 대본 v3(해외발표_7분_대본_v3_261218.md) · 한국어 번역(해외발표_7분_대본_v3_한국어_261218.md). 대본을 고치면 다시 돌린다.
화면 글은 이 파일의 TXT(언어별)에 있다 — 두 언어의 장 · 그림 · 강조 자리는 같다. 한국어 덱의 목표 초는 영어 발표 기준.
판 이름: 피칭판(= 팀 말 A안 · --pitch) · 학술 예비판(= B안 · 기본) · 학술 예비 축소판(--lite). 세 판의 본문 9장은 같다 — 다른 것은 뒤에 붙는 예비 장뿐.
예비 장(12/19 팀 결정 B안 · 독립 검토 셋 반영): R0 한 장 요약 · R1 새로운가 · R2 45.7 % · R3 런은 어디서 · R4 얼마나 흔한가 · R5 한계 · P 가격 · F 양식 견본 + Ref1 원 논문 · Ref2 싱가포르 출처.
이름표: R = 연구(Research) · P = 가격 · F = 양식 · Ref = 출처 — A안 · B안과 글자가 겹치지 않게 12/19 바꿈(옛 A0–A5 · B1 · B3).
학술 예비 축소판(--lite): R0 · P · F · Ref1 · R2 · R5 · Ref2. 발표 중 숫자+Enter 로 그 장으로 바로 간다.
화면 규칙은 화면 구성 v3(R1–R13) 그대로: 장마다 결론 제목 · 강조색 한 곳 · 그림 하나 · 화면 글 25단어 안팎 · 화면 말 = 대본 말.
옛 덱 v1(전문가 대상 9장)은 이 스크립트의 git 이력으로 다시 만들 수 있다(커밋 bd37c3a).
덱 조작: (주소 끝에 ?notes) → / Space 다음 · ← 이전 · N 노트 · S 짧은 판/전체판 · T 연습 타이머 · R 처음부터 · L 장별 기록 · F 전체 화면.
"""
import html, json, re, sys, datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
LANG = "ko" if "--ko" in sys.argv else "en"
SCRIPT_EN = HERE / "해외발표_7분_대본_v3_261218.md"
SCRIPT_KO = HERE / "해외발표_7분_대본_v3_한국어_261218.md"
OUT = HERE / (ARGS[0] if ARGS else ("해외발표_덱_한국어.html" if LANG == "ko" else "해외발표_덱.html"))

ACCENT, INK, SUB, LINE = "#C2410C", "#111827", "#374151", "#6B7280"
WPM = 110

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.\-%]*")


def sections(path):
    md = path.read_text(encoding="utf-8")
    body = md[md.index("\n## 1 · "):]
    body = body.split("\n---\n\n## 단어 수", 1)[0].split("\n---\n", 1)[0]
    return [s for s in re.split(r"(?m)^## ", body) if s.strip()]


def words(s):
    return len(WORD.findall(re.sub(r"[*_]", "", s)))


def short_text(s):
    s = re.sub(r"〔✂\d+ ?.*?〕", "", s, flags=re.S)
    return re.sub(r"〔\+\d+ (.*?)〕", r"\1", s, flags=re.S)


def to_html(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    s = re.sub(r"〔✂(\d+) ?(.*?)〕", r'<span class="cut" title="줄일 후보 \1"><sup>✂\1</sup>\2</span>', s, flags=re.S)
    s = re.sub(r"〔\+(\d+) (.*?)〕", r'<span class="add" title="짧은 판에서만">\2</span>', s, flags=re.S)
    return "".join(f"<p>{p}</p>" for p in s.strip().split("\n") if p.strip())


en = sections(SCRIPT_EN)
assert len(en) == 9, len(en)
notes = []
for s in en:
    head, txt = s.split("\n", 1)
    n_short = words(short_text(txt))
    notes.append({"head": head.strip(), "html": to_html(txt), "short": n_short, "target": round(n_short / WPM * 60)})
if LANG == "ko":
    ko = sections(SCRIPT_KO)
    assert len(ko) == 9, len(ko)
    for n, s in zip(notes, ko):
        head, txt = s.split("\n", 1)
        n["head"], n["html"] = head.strip(), to_html(txt)

TXT = {
    "en": dict(
        strip=["Problem", "Solution", "Business", "Ask"], backup="Backup", badge="",
        c_title="A pre-sequencing check protects microbiome studies",
        c_lines=["The mistake: groups you compare end up on different sequencing runs",
                 "The fix: a pre-sequencing check"],
        c_ask="Ask: could it help your next study?",
        c_team="[Team name] · Soomi Jang — research &amp; business plan · Seungmin Lee — pitch · Sejun Park — Q&amp;A · [University], Korea",
        s2_title="In bigger studies, compared groups can end up on different runs",
        s2=[("6,000+", "participants · GLOW (IMH, TTSH, NHG Polyclinics)"), ("Thousands", "of people · Asian Skin Microbiome Programme"),
            ("15,000+", "records · Korea national programme, next phase")],
        s2_gap="Many sequencing runs", s2_tag="A*STAR · KDCA",
        s3_title="We cannot tell the product effect from the run", s3_before="Before (week 0)", s3_after="After (4 weeks)",
        s3_n="25 samples", s3_conf="confounded",
        s3_cap='Time point and run together explain <b class="num2">45.7%</b> of the differences between samples',
        s3_tag="Public skincare trial · ENA PRJEB44885",
        s4_title="We found no check of run allocation before sequencing",
        s4=[("Batch correction", "after sequencing", "✗ if confounded"),
            ("External quality assessment", "clinical laboratories", "✓ accuracy"),
            ("Reporting guidelines", "STORMS · STREAMS", "report after the fact"),
            ("Which samples go on which run, before sequencing", "", "no check found")],
        s5_title="The allocation table gives a verdict before sequencing", weeks=["Week 0", "Week 2", "Week 4"],
        chips=["✓ One run", "✓ Balanced", "△ Partly confounded", "✗ Confounded", "? Cannot check"], s5_cap="▲ the trial on slide 3",
        s5_unit="numbers = samples on each run",
        s6_title="23 of 48 public studies lost the run information we need", s6_leg="? Cannot check — run information lost (23)",
        s6_line="Product trials we could check: 1 of 4 confounded, 1 partly confounded",
        s6_next="→ So we record runs: the run record form",
        s7_title="Most needed by teams that use outside sequencing labs",
        s7=[("①", "Outside sequencing labs", "hundreds to thousands of samples a month (AMILI)"),
            ("②", "Hospital research cohorts", ""),
            ("③", "National quality programmes", "")],
        s7_offer="Form free · Check US$330–650 per study · First study free",
        s8_title="We have already tested the check on 48 public studies",
        s8=[("Run numbers", "read from raw file headers"), ("Verdict rules", "fixed before counting"),
            ("A confounded design", "found in a published trial")],
        s8_team="[Team name] · Soomi Jang — research &amp; business plan · Seungmin Lee — pitch · Sejun Park — Q&amp;A",
        s9_title="Could this help your next study?",
        s9_concl="Record and check run allocation before sequencing.",
        s9_q="Who decides run allocation in your studies, and is it recorded?",
        s9_try="Try the pre-sequencing check with us, free of charge.", s9_contact="[contact]",
        b1_title="What the study reported", b1_rep="Reported (Hwang et al. 2021)",
        b1_q="“the skincare product appears to regulate the skin microbiome composition”",
        b1_runs="Runs (ENA PRJEB44885)", b1_rl=["Week 0 → run 242", "Week 2 → runs 241, 244", "Week 4 → run 243"],
        b1_concl="We cannot tell product from run. We do not say the result is wrong.",
        b2_title="45.7% depends on the measure; week 0 stands apart in all", b2_h=["Time point (= run)", "Person"],
        b2_r=["Bray–Curtis", "CLR", "Bray–Curtis, six week-0-only genera removed"],
        b2_tag="PERMANOVA R² · permutations within subject (9,999)",
        b3_title="Sources for Singapore",
        b3=["GLOW: over 6,000 participants via IMH, TTSH, NHG Polyclinics — A*STAR GIS press release, 10 Oct 2025",
            "Asian Skin Microbiome Programme: thousands of healthy Singaporeans — A*STAR, 9 Feb 2022",
            "AMILI: external sequencing partners; hundreds to thousands of samples a month — AWS blog, 30 Jan 2023",
            "Clinical laboratories: EQA results reviewed by the CGO; research-only labs need no licence — MOH FAQ, 13 Jan 2026"],
        a_strip="Backup · Project",
        a0_title="Public data showed the gap sits before sequencing",
        a0=[("Data", "48 public skin studies · 1 skincare trial (25 people × 3 time points = 75 samples)"),
            ("Finding", "Week 0: all 25 on run 242 · Week 4: all 25 on run 243 · 23 of 48: no run information left"),
            ("Gap", "No programme we found checks run allocation before sequencing"),
            ("Our check", "Allocation table · run record form · test dataset")],
        a0_lim="Limit: small numbers, public data only.",
        a1_title="Guidelines ask to report batches, not to check before",
        a1=["<b>STORMS item 4.13</b> — report the steps taken so batch effects do not overlap with exposures or outcomes",
            "<b>STREAMS item 6.6</b> — report anticipated or potential batch effects",
            "<b>Batch correction</b> — not as effective when batch effects are confounded with biology (Gibbons 2018; Foxx 2025)",
            "<b>Quality assessment</b> — reference reagents and external quality assessment check accuracy on known samples"],
        a1_lim="Limit: not found in our search — not proof that none exists.",
        a2_title="45.7% is time and run together, not run alone",
        a2_h=["Measure", "Time point (and run)", "Person"],
        a2_r=[("Bray–Curtis", "45.7%", "39.8%"), ("CLR (Aitchison)", "25.7%", "35.2%"),
              ("Bray–Curtis, without six genera common only at week 0", "12.8%", "64.1%")],
        a2_tag="PERMANOVA R² · 9,999 permutations within person",
        a2_lim="Limit: a size, not a cause — product, time and run cannot be split.",
        a3_title="Runs come from raw file headers, not the table",
        a3_hdr_lab="One raw header (week 0) — instrument : <b>run</b> : flow cell",
        a3_rows=[("Raw FASTQ headers (ENA)", "→ run number → allocation: week 0 = run 242 (25/25) · week 4 = run 243 (25/25)"),
                 ("Processed genus table (our course dataset)", "→ size of the difference (PERMANOVA)")],
        a3_extra="Read depth also moved with the run: 30,586 · 25,053 · 49,673 (week 0 · 2 · 4)",
        a3_lim="Limit: a run is only part of a batch; extraction and PCR batches are not visible.",
        a4_title="Four trials show it happens, not how often",
        a4_rows=[("48 public skin studies", "23 with no run information left in public files"),
                 ("4 checkable product trials", "1 confounded · 1 partly confounded · 2 one run"),
                 ("Verdict rules", "fixed before counting")],
        a4_lim="Limit: title-search recall unknown — we do not claim it is common.",
        a5_title="Our evidence is small, public, and run-only",
        a5=["Small numbers: one confounded trial; 4 checkable product trials",
            "Public data only; the title search may miss studies (recall unknown)",
            "A run is only part of a batch — extraction and PCR batches are not visible",
            "The trial's genus table came processed (course dataset); we read only the run numbers ourselves",
            "In the trial, product and run cannot be split — we do not say the published result is wrong",
            "Demand in Singapore not yet confirmed — that is why we ask"],
        p_strip="Backup · Business",
        p_title="The form is free and the check is priced per study",
        p=[("Run record form", "free"), ("Pre-sequencing check", "US$330–650 per study · first study with a partner free"),
           ("Teams sequencing every month", "subscription per run")],
        p_note="Hypothesis — to be set with our first partners · ECB reference rate, 17 Dec 2026: US$1 ≈ ₩1,345",
        p_lim="Assumption: per-study fees alone would need about 320 studies a year for a two-person team — subscriptions and public contracts carry the business.",
        f_title="The run record form has one row per sample",
        f_h=["Sample", "Time point", "Instrument", "Run", "Flow cell", "Sequencing date", "Same-run controls"],
        f_r=[("ERR5924097", "week 0", "M04177", "242", "000000000-CW4R9", "—", "none in public data"),
             ("ERR5924103", "week 2", "M04177", "241", "000000000-CW4RL", "—", "none in public data"),
             ("ERR5924147", "week 4", "M04177", "243", "000000000-J2766", "—", "none in public data")],
        f_note="Filled from the skincare trial's raw files · — = not in the public files · the full form also records the sequencing lab, lane, extraction and PCR batches",
        page_title="A pre-sequencing check protects microbiome studies — draft", tl="",
    ),
    "ko": dict(
        strip=["문제", "해결", "사업", "요청"], backup="예비", badge="한국어 이해용 · 발표는 영어 덱으로",
        c_title="시퀀싱 전 점검이 마이크로바이옴 연구를 지킨다",
        c_lines=["실수: 비교할 집단들이 서로 다른 시퀀싱 런에 들어간다",
                 "해결: 시퀀싱 전 점검(pre-sequencing check)"],
        c_ask="요청: 여러분의 다음 연구에 도움이 될까요?",
        c_team="[팀 이름] · 장수미 — 조사와 사업계획 · 이승민 — 발표 · 박세준 — 질의응답 · [학교], 한국",
        s2_title="큰 연구에서는 비교할 집단들이 서로 다른 런에 들어갈&nbsp;수&nbsp;있다",
        s2=[("6,000명+", "참가자 · GLOW (IMH · TTSH · NHG 폴리클리닉)"), ("수천 명", "아시아 피부 마이크로바이옴 프로그램"),
            ("15,000건+", "기록 · 한국 국가 사업 다음 단계")],
        s2_gap="여러 시퀀싱 런", s2_tag="A*STAR · 질병청",
        s3_title="제품 효과와 런 효과를 가를 수 없다", s3_before="사용 전 (0주)", s3_after="사용 후 (4주)",
        s3_n="시료 25", s3_conf="교란",
        s3_cap='시점과 런이 함께 시료 사이 차이의 <b class="num2">45.7%</b>를 설명',
        s3_tag="공개 스킨케어 시험 · ENA PRJEB44885",
        s4_title="시퀀싱 전에 런 배정을 점검하는 곳은 찾지 못했다",
        s4=[("배치 보정", "시퀀싱 뒤", "✗ 교란이면 안 됨"),
            ("외부정도관리", "임상 검사실", "✓ 정확도"),
            ("보고 지침", "STORMS · STREAMS", "끝난 뒤 보고"),
            ("어떤 시료가 어떤 런에 — 시퀀싱 전", "", "점검을 찾지&nbsp;못함")],
        s5_title="배정표가 시퀀싱 전에 판정을 낸다", weeks=["0주", "2주", "4주"],
        chips=["✓ 한 런", "✓ 균형", "△ 부분 교란", "✗ 교란", "? 확인 불가"], s5_cap="▲ 3장에서 본 시험",
        s5_unit="숫자 = 런마다 들어간 시료 수",
        s6_title="공개 연구 48건 중 23건에는 필요한 런 정보가 남아&nbsp;있지&nbsp;않았다", s6_leg="? 확인 불가 — 런 정보가 사라짐 (23)",
        s6_line="점검할 수 있었던 제품 시험 4건: 교란 1 · 부분 교란 1",
        s6_next="→ 그래서 런을 기록한다: 런 기록 양식",
        s7_title="바깥 시퀀싱 업체를 쓰는 팀에 가장 필요하다",
        s7=[("①", "바깥 시퀀싱 업체", "한 달 수백–수천 시료 (AMILI)"),
            ("②", "병원 연구 코호트", ""),
            ("③", "국가 정도관리 사업", "")],
        s7_offer="양식 무료 · 점검 연구 한 건 US$330–650 · 첫 연구 무료",
        s8_title="우리는 이미 공개 연구 48건으로 점검을 시험해 봤다",
        s8=[("런 번호", "원자료 파일 헤더에서 읽음"), ("판정 규칙", "세어 보기 전에 고정"),
            ("교란된 설계", "발표된 시험에서 찾음")],
        s8_team="[팀 이름] · 장수미 — 조사와 사업계획 · 이승민 — 발표 · 박세준 — 질의응답",
        s9_title="여러분의 다음 연구에 도움이 될까요?",
        s9_concl="시퀀싱 전에 런 배정을 기록하고 점검하세요.",
        s9_q="여러분의 연구에서는 누가 런 배정을 정하고, 그 배정을 기록하나요?",
        s9_try="시퀀싱 전 점검을 저희와 무료로 함께 해 보세요.", s9_contact="[연락처]",
        b1_title="원 논문이 보고한 것", b1_rep="보고 (Hwang 외 2021)",
        b1_q="“스킨케어 제품이 피부 마이크로바이옴 구성을 조절하는 것으로 보인다” (원문 번역)",
        b1_runs="런 (ENA PRJEB44885)", b1_rl=["0주 → run 242", "2주 → run 241, 244", "4주 → run 243"],
        b1_concl="제품과 런을 가를 수 없다. 결과가 틀렸다고 말하지는 않는다.",
        b2_title="45.7%는 척도에 따라 달라진다 — 어느 쪽이든 0주는 따로 떨어진다", b2_h=["시점(= 런)", "사람"],
        b2_r=["Bray–Curtis", "CLR", "Bray–Curtis, 0주 전용 6속 뺌"],
        b2_tag="PERMANOVA R² · 사람 안에서 섞기 9,999번",
        b3_title="싱가포르 근거",
        b3=["GLOW: IMH · TTSH · NHG 폴리클리닉을 통해 6,000명 이상 — A*STAR GIS 보도자료, 2025-10-10",
            "아시아 피부 마이크로바이옴 프로그램: 건강한 싱가포르인 수천 명 — A*STAR, 2022-02-09",
            "AMILI: 외부 시퀀싱 파트너 · 한 달 수백–수천 시료 — AWS 블로그, 2023-01-30",
            "임상 검사실: 외부정도관리 결과를 책임자가 검토 · 연구 전용 검사실은 면허 불요 — 보건부 FAQ, 2026-01-13"],
        a_strip="예비 · 프로젝트",
        a0_title="공개 자료가 보여 준 빈칸은 시퀀싱 전에 있다",
        a0=[("자료", "공개 피부 연구 48건 · 스킨케어 시험 1건(25명 × 3시점 = 시료 75)"),
            ("발견", "0주 25개 모두 run 242 · 4주 25개 모두 run 243 · 48건 중 23건은 런 정보가 남아 있지 않음"),
            ("빈칸", "시퀀싱 전에 런 배정을 점검하는 프로그램은 찾지 못함"),
            ("우리 점검", "배정표 · 런 기록 양식 · 시험용 가상 데이터")],
        a0_lim="한계: 숫자가 작고 공개 자료만 썼다.",
        a1_title="지침은 배치를 보고하라고만 하고, 미리 점검하라고는 하지 않는다",
        a1=["<b>STORMS 4.13</b> — 배치 효과가 노출 · 결과와 겹치지 않게 한 조치를 보고",
            "<b>STREAMS 6.6</b> — 예상되는 배치 효과를 보고",
            "<b>배치 보정</b> — 배치가 생물학적 신호와 교란되면 잘 듣지 않음(Gibbons 2018 · Foxx 2025)",
            "<b>정도관리</b> — 표준물질 · 외부정도관리는 알려진 시료로 정확도를 봄"],
        a1_lim="한계: 우리가 찾은 범위에서 못 찾음 — 없다는 증명은 아님.",
        a2_title="45.7%는 런만이 아니라 시점과 런을 합친 값이다",
        a2_h=["척도", "시점(과 런)", "사람"],
        a2_r=[("Bray–Curtis", "45.7%", "39.8%"), ("CLR (Aitchison)", "25.7%", "35.2%"),
              ("Bray–Curtis, 0주에만 많은 6속을 뺌", "12.8%", "64.1%")],
        a2_tag="PERMANOVA R² · 사람 안에서 섞기 9,999번",
        a2_lim="한계: 크기일 뿐 원인이 아니다 — 제품 · 시점 · 런을 가를 수 없다.",
        a3_title="런은 표가 아니라 원자료 헤더에서 읽었다",
        a3_hdr_lab="원자료 헤더 한 줄(0주) — 장비 : <b>런</b> : 플로셀",
        a3_rows=[("원자료 FASTQ 헤더 (ENA)", "→ 런 번호 → 배정: 0주 = run 242 (25/25) · 4주 = run 243 (25/25)"),
                 ("처리된 속 수준 표 (수업 제공 자료)", "→ 차이의 크기 (PERMANOVA)")],
        a3_extra="리드 수도 런과 함께 움직였다: 30,586 · 25,053 · 49,673 (0 · 2 · 4주)",
        a3_lim="한계: 런은 배치의 일부 — 추출 · PCR 배치는 보이지 않는다.",
        a4_title="시험 4건은 ‘일어난다’를 보여 줄 뿐, ‘얼마나 자주’는 아니다",
        a4_rows=[("공개 피부 연구 48건", "23건은 공개 파일에 런 정보가 남아 있지 않음"),
                 ("점검 가능한 제품 시험 4건", "교란 1 · 부분 교란 1 · 한 런 2"),
                 ("판정 규칙", "세어 보기 전에 고정")],
        a4_lim="한계: 제목 검색이라 재현율 모름 — 흔하다고 주장하지 않는다.",
        a5_title="우리 증거는 작고, 공개 자료이고, 런만 본다",
        a5=["숫자가 작다: 교란 시험 1건 · 점검 가능한 제품 시험 4건",
            "공개 자료만 · 제목 검색이라 빠진 연구가 있을 수 있다(재현율 모름)",
            "런은 배치의 일부 — 추출 · PCR 배치는 보이지 않는다",
            "시험의 속 수준 표는 처리된 채로 받았다(수업 자료) — 우리가 직접 읽은 것은 런 번호",
            "그 시험에서 제품과 런을 가를 수 없다는 것까지만 — 발표된 결과가 틀렸다고 말하지 않는다",
            "싱가포르 수요는 아직 확인 전 — 그래서 여쭙는다"],
        p_strip="예비 · 사업",
        p_title="양식은 무료, 점검은 연구 한 건 단위로 받는다",
        p=[("런 기록 양식", "무료"), ("시퀀싱 전 점검", "연구 한 건 US$330–650 · 파트너와의 첫 연구 무료"),
           ("매달 시퀀싱하는 팀", "런 단위 정기 이용")],
        p_note="가설 — 첫 파트너와 함께 정함 · 유럽중앙은행 기준 환율 2026-12-17: 1달러 ≈ 1,345원",
        p_lim="가정: 한 건 값만으로는 2명 팀에 해마다 약 320건이 필요하다 — 사업의 뼈대는 정기 이용과 공공 계약.",
        f_title="런 기록 양식은 시료마다 한 줄을 적는다",
        f_h=["시료", "시점", "장비", "런", "플로셀", "시퀀싱 날짜", "같은 런 대조"],
        f_r=[("ERR5924097", "0주", "M04177", "242", "000000000-CW4R9", "—", "공개 자료에 없음"),
             ("ERR5924103", "2주", "M04177", "241", "000000000-CW4RL", "—", "공개 자료에 없음"),
             ("ERR5924147", "4주", "M04177", "243", "000000000-J2766", "—", "공개 자료에 없음")],
        f_note="스킨케어 시험의 원자료로 채움 · — = 공개 파일에 없음 · 전체 양식에는 시퀀싱 기관 · 레인 · 추출 · PCR 배치도 적음",
        page_title="시퀀싱 전 점검이 마이크로바이옴 연구를 지킨다 — 한국어 이해용 초안", tl="영어 발표 기준 ",
    ),
}
T = TXT[LANG]


def strip(k):
    cur = T["strip"][k]
    return '<div class="strip">' + " · ".join(
        f'<span class="{"on" if x == cur else ""}">{x}</span>' for x in T["strip"]) + "</div>"


def dots(x0, y, pattern, r=7, step=18):
    return "".join(f'<circle cx="{x0 + i * step}" cy="{y}" r="{r}" fill="{INK if f else "#fff"}" stroke="{INK}" stroke-width="2"/>'
                   for i, f in enumerate(pattern))


def arrow(x1, x2, y):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2 - 12}" y2="{y}" stroke="{LINE}" stroke-width="3"/>'
            f'<path d="M{x2 - 14},{y - 9} L{x2},{y} L{x2 - 14},{y + 9} Z" fill="{LINE}"/>')


def s2_fig():
    out = ['<div class="tiles nums">']
    for big, small in T["s2"]:
        out.append(f'<div class="tile" style="width:265px;height:230px;padding:22px 18px"><div class="big">{big}</div><div class="ts">{small}</div></div>')
    out.append('<div class="arr">→</div>')
    out.append(f'<div class="tile hotbox" style="width:200px;height:230px;justify-content:center;padding:22px 18px"><div class="tt" style="font-size:30px">{T["s2_gap"]}</div></div>')
    return "".join(out) + "</div>"


S3_SVG = f'''<svg viewBox="0 0 1152 300" class="fig" role="img" aria-label="{T['s3_before']}: run 242 (25). {T['s3_after']}: run 243 (25).">
<text x="0" y="78" class="lab">{T['s3_before']}</text><text x="0" y="110" class="tag">{T['s3_n']}</text>{dots(250, 80, [1] * 25)}{arrow(700, 820, 80)}
<rect x="840" y="45" width="200" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="940" y="91" class="box" text-anchor="middle">run 242</text>
<text x="940" y="172" text-anchor="middle" class="neq">≠</text><text x="990" y="166" class="conf">{T['s3_conf']}</text>
<text x="0" y="228" class="lab">{T['s3_after']}</text><text x="0" y="260" class="tag">{T['s3_n']}</text>{dots(250, 230, [0] * 25)}{arrow(700, 820, 230)}
<rect x="840" y="195" width="200" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="940" y="241" class="box" text-anchor="middle">run 243</text>
</svg>'''


def tiles(items, w, h, fs):
    out = ['<div class="tiles">']
    for it in items:
        cls = "tile dash" if it.get("gap") else "tile"
        out.append(f'<div class="{cls}" style="width:{w}px;height:{h}px;font-size:{fs}px">'
                   f'<div class="tt">{it["t"]}</div><div class="ts">{it.get("s", "")}</div>'
                   f'<div class="tr">{it.get("r", "")}</div></div>')
    return "".join(out) + "</div>"


S4 = tiles([{"t": t, "s": s, "r": r} for t, s, r in T["s4"][:3]]
           + [{"t": T["s4"][3][0], "s": "", "r": T["s4"][3][2], "gap": True}], 250, 280, 25)


def grid():
    runs = ["run 241", "run 242", "run 243", "run 244"]
    w0, w2, w4 = T["weeks"]
    cells = {(w0, 1): 25, (w2, 0): 22, (w2, 3): 3, (w4, 2): 25}
    out = [f'<svg viewBox="0 0 640 260" class="grid" role="img" aria-label="{w0}: run 242 (25) · {w2}: run 241 (22), run 244 (3) · {w4}: run 243 (25)">']
    for j, r in enumerate(runs):
        out.append(f'<text x="{190 + j * 115}" y="28" class="gh" text-anchor="middle">{r}</text>')
    for i, w in enumerate(T["weeks"]):
        y = 50 + i * 70
        out.append(f'<text x="0" y="{y + 38}" class="gh2">{w}</text>')
        for j in range(4):
            x = 190 + j * 115
            out.append(f'<rect x="{x - 50}" y="{y}" width="100" height="60" fill="none" stroke="#D1D5DB"/>')
            if (w, j) in cells:
                out.append(f'<rect x="{x - 28}" y="{y + 7}" width="56" height="46" rx="6" fill="{INK}"/>'
                           f'<text x="{x}" y="{y + 38}" class="gn" text-anchor="middle">{cells[(w, j)]}</text>')
    return "".join(out) + "</svg>"


c = T["chips"]
CHIPS = (f'<div class="chips"><div class="chip">{c[0]}</div><div class="chip">{c[1]}</div><div class="chip">{c[2]}</div>'
         f'<div class="chipcol"><div class="chip hot">{c[3]}</div><div class="cap">{T["s5_cap"]}</div></div>'
         f'<div class="chip">{c[4]}</div></div>')


def waffle():
    out = [f'<svg viewBox="0 0 860 160" class="waffle" role="img" aria-label="48 · {T["s6_leg"]}">']
    for k in range(48):
        r, cc = divmod(k, 16)
        x, y = cc * 54, r * 54
        out.append(f'<rect x="{x}" y="{y}" width="44" height="44" rx="4" fill="{ACCENT}"></rect>' if k < 23 else
                   f'<rect x="{x + 1}" y="{y + 1}" width="42" height="42" rx="4" fill="#fff" stroke="{LINE}" stroke-width="2"></rect>')
    return "".join(out) + "</svg>"


def s7_fig():
    out = ['<div class="tiles">']
    for k, (num, t, s) in enumerate(T["s7"]):
        out.append(f'<div class="tile{" key" if k == 0 else ""}" style="width:340px;height:270px;font-size:26px">'
                   f'<div class="num">{num}</div><div class="tt">{t}</div><div class="ts">{s}</div></div>')
    return "".join(out) + "</div>"


def s8_fig():
    out = ['<div class="tiles">']
    for k, (a, b) in enumerate(T["s8"]):
        out.append(f'<div class="tile{" key" if k == 0 else ""}" style="width:340px;height:230px;font-size:30px">'
                   f'<div class="tt">{a}</div><div class="ts" style="font-size:24px">{b}</div></div>')
    return "".join(out) + "</div>"


BADGE = f'<p class="badge">{T["badge"]}</p>' if T["badge"] else ""
SLIDES = [
    f'''<section class="slide cover">{BADGE}
<h1 class="hot">{T['c_title']}</h1>
<p class="l1">{T['c_lines'][0]}</p>
<p class="l1">{T['c_lines'][1]}</p>
<p class="l1 b">{T['c_ask']}</p>
<p class="team">{T['c_team']}</p></section>''',
    f'''<section class="slide">{strip(0)}
<h1>{T['s2_title']}</h1>{s2_fig()}
<p class="tagline" style="margin-top:22px">{T['s2_tag']}</p></section>''',
    f'''<section class="slide">{strip(0)}
<h1>{T['s3_title']}</h1>{S3_SVG}
<p class="cap2">{T['s3_cap']}</p>
<p class="tagline">{T['s3_tag']}</p></section>''',
    f'''<section class="slide">{strip(0)}
<h1>{T['s4_title']}</h1>{S4}</section>''',
    f'''<section class="slide">{strip(1)}
<h1>{T['s5_title']}</h1>
<div class="s7">{grid()}<p class="gunit">{T['s5_unit']}</p><div class="down">▼</div>{CHIPS}</div></section>''',
    f'''<section class="slide">{strip(1)}
<h1>{T['s6_title']}</h1>
<div class="s8">{waffle()}
<p class="legend"><span class="sw"></span>{T['s6_leg']}</p>
<p class="l2">{T['s6_line']}</p>
<p class="next">{T['s6_next']}</p></div></section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s7_title']}</h1>{s7_fig()}
<p class="l2" style="margin-top:30px">{T['s7_offer']}</p></section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s8_title']}</h1>{s8_fig()}
<p class="team">{T['s8_team']}</p></section>''',
    f'''<section class="slide">{strip(3)}
<h1>{T['s9_title']}</h1>
<p class="l1">{T['s9_q']}</p>
<p class="try">{T['s9_try']}</p>
<p class="team">{T['s9_contact']}</p></section>''',
]

PITCH = "--pitch" in sys.argv  # 피칭판: Ref1 · Ref2 만 (12/19 — 옛 덱 v3 자리를 고친 본문으로 바꿈)
LITE = "--lite" in sys.argv  # 학술 예비 축소판: R0 · P · F · Ref1 · R2 · R5 · Ref2 (12/19 검토 반영 — 옛 B2 대신 R2)


def a_head(k):
    return f'<section class="slide backup"><div class="strip"><span class="on">{T["a_strip"]}</span></div>\n<h1>{T[k + "_title"]}</h1>'


def lim(k):
    return f'<p class="lim">{T[k + "_lim"]}</p></section>'


def a0_fig():
    out = ['<div class="tiles flow">']
    for n, (lab, txt) in enumerate(T["a0"]):
        if n:
            out.append('<div class="farr">→</div>')
        cls = "tile dash" if n == 2 else "tile"
        out.append(f'<div class="{cls}" style="width:248px;height:250px;font-size:21px"><div class="tt">{lab}</div><div class="ts" style="font-size:20px">{txt}</div></div>')
    return "".join(out) + "</div>"


def rows(r):
    return '<table class="tb2">' + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in r) + "</table>"


BK = {
    "R0": a_head("a0") + a0_fig() + lim("a0"),
    "R1": a_head("a1") + '<ul class="src">' + "".join(f"<li>{x}</li>" for x in T["a1"]) + "</ul>" + lim("a1"),
    "R2": a_head("a2") + f'<table class="tb"><tr>' + "".join(f"<th>{h}</th>" for h in T["a2_h"]) + "</tr>"
          + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in T["a2_r"]) + "</table>"
          + f'<p class="tagline">{T["a2_tag"]}</p>' + lim("a2"),
    "R3": a_head("a3") + f'<p class="hdrlab">{T["a3_hdr_lab"]}</p><p class="hdr">@ERR5924097.1 M04177:<b>242</b>:000000000-CW4R9:1:1101:10009:15073/1</p>'
          + rows(T["a3_rows"]) + f'<p class="l2" style="font-size:22px;margin-top:16px">{T["a3_extra"]}</p>' + lim("a3"),
    "R4": a_head("a4") + rows(T["a4_rows"]) + lim("a4"),
    "R5": a_head("a5") + '<ul class="src">' + "".join(f"<li>{x}</li>" for x in T["a5"]) + "</ul></section>",
    "P": f'<section class="slide backup"><div class="strip"><span class="on">{T["p_strip"]}</span></div>\n<h1>{T["p_title"]}</h1>'
         + '<div class="tiles flow">' + '<div class="farr">→</div>'.join(
             f'<div class="tile{" key" if n == 1 else ""}" style="width:330px;height:220px;font-size:26px"><div class="tt">{a}</div><div class="ts" style="font-size:22px">{b}</div></div>'
             for n, (a, b) in enumerate(T["p"])) + "</div>"
         + f'<p class="note">{T["p_note"]}</p><p class="lim">{T["p_lim"]}</p></section>',
    "F": f'<section class="slide backup"><div class="strip"><span class="on">{T["p_strip"]}</span></div>\n<h1>{T["f_title"]}</h1>'
         + '<table class="tb2 tbf"><tr>' + "".join(f"<th>{h}</th>" for h in T["f_h"]) + "</tr>"
         + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in T["f_r"]) + "</table>"
         + f'<p class="note">{T["f_note"]}</p></section>',
    "Ref1": f'''<section class="slide backup"><div class="strip"><span class="on">{T['backup']}</span></div>
<h1>{T['b1_title']}</h1>
<div class="two"><div><h2>{T['b1_rep']}</h2>
<p><i>Cutibacterium</i> 10.01% → 19.61% → 26.41%</p><p><i>Staphylococcus</i> 6.08% → 19.59% → 14.62%</p>
<p class="q">{T['b1_q']}</p></div>
<div><h2>{T['b1_runs']}</h2>{''.join(f'<p>{x}</p>' for x in T['b1_rl'])}</div></div>
<p class="concl">{T['b1_concl']}</p></section>''',
    "Ref2": f'''<section class="slide backup"><div class="strip"><span class="on">{T['backup']}</span></div>
<h1>{T['b3_title']}</h1>
<ul class="src">{''.join(f'<li>{x}</li>' for x in T['b3'])}</ul></section>''',
}
ORDER = ["Ref1", "Ref2"] if PITCH else ["R0", "P", "F", "Ref1", "R2", "R5", "Ref2"] if LITE else ["R0", "R1", "R2", "R3", "R4", "R5", "P", "F", "Ref1", "Ref2"]
SLIDES += [BK[k].replace('<span class="on">', f'<span class="on">{k} · ', 1) for k in ORDER]

KO = [
    "볼 것: 제목. 제품 이름은 ‘시퀀싱 전 점검(pre-sequencing check)’ 하나 — 배정표 · 런 기록 양식 · 시험용 데이터는 그 안의 부품. 요청 미리.",
    "볼 것: ‘여러 시퀀싱 런’ 칸 → 그래서 비교 집단이 다른 런에 갈 수 있다(제목). 숫자 단위: 참가자 · 사람 · 기록. 태아 오보는 줄일 후보(✂2).",
    "볼 것: ≠ 와 ‘confounded’ — 이 장에서 이름을 붙인다. 0주 25 · 4주 25 모두 각각 한 런(75/75). 원 논문 결론은 예비 Ref1.",
    "볼 것: 점선 칸. 싱가포르 CGO 구절은 줄일 후보(✂3). ‘confounded’ 하나로 씀(‘fully’ 안 씀).",
    "볼 것: ✗ Confounded = 3장의 시험. 양식 · 시험용 데이터는 전체판에서만 말로(✂4).",
    "볼 것: 23칸(= 5장의 ‘확인 불가’) → 그래서 런 기록 양식(마지막 줄). 1 교란 · 1 부분 교란 · ‘흔하다’고 하지 않는다.",
    "볼 것: ① 칸 + 가격 줄(US$330–650 · 유럽중앙은행 2026-12-17 · 발표 날 다시 확인). AMILI 는 칭찬 · 사실만.",
    "볼 것: 런 번호 칸 — ‘왜 우리’의 근거(이미 48건으로 시험해 봤다 · 칸은 6장과 다른 근거: 헤더 · 규칙 · 교란 설계). 팀 줄 역할은 23일 회의에서 ‘실제로 한 일’로 고칠 것.",
    "볼 것: 강조된 줄 = 실제 요청(무료로 함께). 제목 질문은 대본 첫마디 · 결론 문장은 화면에 없이 말로만. 유료 약속 질문 아님.",
]
KO_BK = {
    "R0": "예비(학술 · 12/19 팀 결정 B안 = 학술 예비판) — ‘학생들이 무엇을 했나’에 30초로 답하는 한 장(팀원이 말한 학술 버전). 한계 한 줄 포함.",
    "R1": "예비(학술) — ‘원래 하는 일 아니냐 · 새로운가’. STORMS 4.13 · STREAMS 6.6 은 보고만(E160 · E161) · 보정 한계(E166 · E167) · 정도관리는 정확도(E169 · E170 · E173).",
    "R2": "예비(학술) — ‘45.7 % 는 런이냐 시점이냐’: 가를 수 없다는 것이 우리 주장 · 교란 판단은 배정(25/25 · 25/25)에서 나옴 · 45.7 % 는 크기일 뿐(E93 · E94).",
    "R3": "예비(학술) — ‘처리된 표로 런을 어떻게 알았나’: 런은 원자료 헤더(code 24 · 26 · 헤더는 12/17 다시 받은 ERR5924097) · 표는 크기에만 · 표 처리는 우리가 정하지 않음.",
    "R4": "예비(학술) — ‘얼마나 흔하냐’: 빈도는 말하지 않음 · 23/48 은 볼 수조차 없음 · 판정 규칙은 세어 보기 전에 고정(E103 · E104).",
    "R5": "예비(학술) — 한계 모음. 질문 전에 먼저 말해도 된다.",
    "P": "예비(사업) — ‘얼마냐 · 어떻게 돈을 버나’. 가격 가설(사업계획서 3-1 · 질의응답 카드) · 뼈대는 정기 이용 · 공공 계약.",
    "F": "예비(사업) — ‘그 양식이 어떻게 생겼나’. 값은 07 원자료 헤더(12/17 다시 받음) · 날짜 · 대조는 공개 자료에 없음(E104 — 07 음성 대조 0).",
    "Ref1": "예비 — 질문이 나올 때만(12/18 팀 결정: 예비 장으로 둠 · 특정 회사 시험의 결론을 짚는 장). 원문 PMC8494714(재대조 ✅).",
    "Ref2": "예비 — 싱가포르 숫자의 출처 질문용(`싱가포르_확인_261218.md`).",
}
KO += [KO_BK[k] for k in ORDER]
TITLE_KEY = {"R0": "a0_title", "R1": "a1_title", "R2": "a2_title", "R3": "a3_title", "R4": "a4_title", "R5": "a5_title",
             "P": "p_title", "F": "f_title", "Ref1": "b1_title", "Ref2": "b3_title"}


def _bt(k):
    return T[TITLE_KEY[k]]


notes += [{"head": k + " · " + _bt(k), "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0} for k in ORDER]
for n, k in zip(notes, KO):
    n["ko"] = k

EXTRA_CSS = """
.nums{align-items:center}.big{font-size:44px;font-weight:700;line-height:1.05;margin-bottom:14px}.nums .ts{font-size:22px;margin-top:0}
.arr{font-size:54px;color:LINE;padding:0 4px}
.plus{font-size:22px;color:SUB;margin:18px 0 0}
.mk{font-size:23px;fill:INK}.hotmk{fill:ACCENT;font-weight:700}
.src{font-size:23px;line-height:1.45;padding-left:24px;margin:0}.src li{margin-bottom:12px}
.tb2{border-collapse:collapse;font-size:21px;width:100%}.tb2 th,.tb2 td{border-bottom:1.5px solid #D1D5DB;padding:11px 14px;text-align:left;vertical-align:top}.tb2 th{font-size:18px;color:SUB}
.note{font-size:21px;color:SUB;margin:14px 0 0}
.flow{align-items:stretch}
.hotbox{border:3px solid ACCENT;color:ACCENT}.conf{font-size:26px;font-weight:700;fill:ACCENT}
.gunit{font-size:20px;color:SUB;margin:4px 0 0}
.try{font-size:34px;font-weight:700;color:ACCENT;margin:18px 0 0;line-height:1.3}
.tbf{font-size:19px}.tbf td,.tbf th{padding:9px 10px}.tbf th{font-size:20px}
.tb2 tr:last-child td{border-bottom:none}
.next{font-size:26px;font-weight:700;margin:22px 0 0}.farr{font-size:40px;color:LINE;align-self:center}
.lim{font-size:21px;color:SUB;margin:18px 0 0;border-top:1.5px solid #D1D5DB;padding-top:10px}
.hdrlab{font-size:21px;color:SUB;margin:0 0 6px}.hdr{font-family:Consolas,monospace;font-size:22px;background:#F3F4F6;padding:10px 14px;border-radius:8px;margin:0 0 18px}.hdr b{color:ACCENT}
"""

CSS = """
*{box-sizing:border-box}html,body{margin:0;height:100%;word-break:keep-all;background:#E5E7EB;font-family:"Segoe UI","Helvetica Neue",Arial,"Malgun Gothic",sans-serif;color:INK}
#stage{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}
#deck{width:1280px;height:720px;position:relative;transform-origin:center center}
.slide{position:absolute;inset:0;background:#fff;padding:56px 64px;display:none;flex-direction:column;box-shadow:0 2px 12px rgba(0,0,0,.15)}
.slide.cur{display:flex}
.strip{font-size:22px;color:LINE;letter-spacing:.02em;margin-bottom:14px}.strip .on{color:INK;font-weight:700}
h1{font-size:44px;line-height:1.15;margin:0 0 30px;font-weight:700;letter-spacing:-.01em}
h1.hot,.hot{color:ACCENT}
.cover{justify-content:center}.cover h1{font-size:60px;margin-bottom:40px}
.badge{position:absolute;bottom:40px;right:64px;font-size:18px;color:SUB;border:1.5px solid LINE;border-radius:20px;padding:4px 14px;margin:0}
.l1{font-size:30px;margin:0 0 14px}.b{font-weight:700}.team{font-size:22px;color:SUB;margin-top:auto}
.fig{width:100%;height:auto}.lab{font-size:28px;font-weight:600;fill:INK}.lab2{font-size:26px;fill:INK}.box{font-size:30px;font-weight:700;fill:INK}
.neq{font-size:76px;font-weight:700;fill:ACCENT}.ph{font-size:32px;font-weight:700}.tag{font-size:22px;fill:SUB}
.cap2{font-size:30px;margin:18px 0 6px}.num2{font-size:40px}.tagline{font-size:22px;color:SUB;margin:6px 0 0}
.tiles{display:flex;gap:26px;align-items:stretch;margin-top:10px}
.tile{border:1.5px solid LINE;border-radius:14px;padding:26px 22px;display:flex;flex-direction:column}
.tile .tt{font-weight:700;line-height:1.2}.tile .ts{color:SUB;margin-top:12px;font-size:.85em}.tile .tr{margin-top:auto;font-size:.95em}
.tile.dash{border:3px dashed ACCENT;color:ACCENT}.tile.dash .ts{color:ACCENT}
.tile .num{font-size:44px;line-height:1;margin-bottom:22px;color:LINE}.tile.key{border:4px solid ACCENT}.tile.key .num{color:ACCENT}
.s7{display:flex;flex-direction:column;align-items:center}.grid{width:620px;height:auto}.gh{font-size:22px;fill:SUB}.gh2{font-size:22px;font-weight:600;fill:INK}.gn{font-size:20px;fill:#fff;font-weight:700}
.down{font-size:24px;color:LINE;margin:2px 0 10px}
.chips{display:flex;gap:16px;align-items:flex-start}.chip{border:1.5px solid LINE;border-radius:30px;padding:10px 20px;font-size:24px;white-space:nowrap}
.chipcol{display:flex;flex-direction:column;align-items:center}.chip.hot{border:3px solid ACCENT;color:ACCENT;font-weight:700}.cap{color:ACCENT;font-size:24px;margin-top:8px}
.s8{display:flex;flex-direction:column}.waffle{width:860px;height:auto}.legend{font-size:26px;margin:22px 0 0;display:flex;align-items:center;gap:12px}
.sw{display:inline-block;width:26px;height:26px;border-radius:4px;background:ACCENT}.l2{font-size:26px;margin:26px 0 0}
.concl{font-size:34px;line-height:1.3;margin:10px 0 26px}
.backup h1{font-size:38px}.two{display:flex;gap:60px}.two>div{flex:1}.two h2{font-size:24px;color:SUB;margin:0 0 14px}.two p{font-size:26px;margin:0 0 10px}.q{font-style:italic}
.tb{border-collapse:collapse;font-size:26px;margin-top:6px}.tb th,.tb td{border-bottom:1.5px solid #D1D5DB;padding:14px 26px;text-align:right}.tb th:first-child,.tb td:first-child{text-align:left}.tb th{font-size:20px;color:SUB}
#notes{position:fixed;left:0;right:0;bottom:0;height:40vh;background:#fff;border-top:3px solid INK;padding:12px 22px;overflow:auto;display:none;font-size:18px;line-height:1.5;z-index:5}
#notes.on{display:block}#nbar{font-family:Consolas,monospace;font-size:16px;color:SUB;margin-bottom:6px}#nbar b{color:INK}.over{color:ACCENT!important;font-weight:700}
#nko{font-size:16px;color:SUB;margin-bottom:8px}#ntext p{margin:0 0 8px}
#ntext .cut{color:#9CA3AF;text-decoration:line-through}#ntext .add{display:inline;background:#FFF7ED}
body.full #ntext .cut{color:INK;text-decoration:none}body.full #ntext .add{display:none}
#ntext sup{color:ACCENT;font-size:11px;margin-right:2px}
#laps{position:fixed;top:12px;right:12px;background:#fff;border:2px solid INK;padding:10px 14px;font-family:Consolas,monospace;font-size:14px;display:none;z-index:6;white-space:pre}
#help{position:fixed;left:10px;bottom:8px;font-size:12px;color:LINE;z-index:4}
@media print{@page{size:13.333in 7.5in;margin:0}html,body{background:#fff}#stage{position:static;display:block}#deck{transform:none!important;width:auto;height:auto}
.slide{position:relative;display:flex!important;width:1280px;height:720px;page-break-after:always;box-shadow:none;zoom:.96}#notes,#laps,#help{display:none!important}}
"""
CSS = CSS.replace("ACCENT", ACCENT).replace("INK", INK).replace("SUB", SUB).replace("LINE", LINE)

JS = r"""
const S=[...document.querySelectorAll('.slide')],N=NOTES,deck=document.getElementById('deck');
let i=Math.max(0,Math.min(S.length-1,(parseInt(location.hash.slice(1))||1)-1));
let run=false,t0=0,acc=0,slideStart=0,slideAcc=0,laps=[],numBuf='',numT=null;
const fmt=s=>{s=Math.max(0,Math.round(s));return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const now=()=>performance.now()/1000;
function total(){return acc+(run?now()-t0:0)}
function slideT(){return slideAcc+(run?now()-slideStart:0)}
function fit(){const k=Math.min(innerWidth/1280,(document.getElementById('notes').classList.contains('on')?innerHeight*0.6:innerHeight)/720)*0.97;
 deck.style.transform='scale('+k+')';document.getElementById('stage').style.bottom=document.getElementById('notes').classList.contains('on')?'40vh':'0'}
function lap(){if(run||slideAcc>0){laps.push([i,slideT()]);}}
function go(j){if(j<0||j>=S.length||j===i)return;lap();S[i].classList.remove('cur');i=j;S[i].classList.add('cur');
 slideAcc=0;slideStart=now();location.hash=i+1;draw()}
function draw(){const n=N[i];document.getElementById('nhead').textContent=n.head;
 document.getElementById('nko').textContent=n.ko;document.getElementById('ntext').innerHTML=n.html;tick()}
function tick(){const n=N[i],st=slideT(),tt=total();
 document.getElementById('nbar').innerHTML=`장 <b>${i+1}/${S.length}</b> · ${TL}목표 <b>${n.target||'-'}초</b>(영어 짧은 판 ${n.short}단어 ÷ 분당 110) · 이 장 <b class="${n.target&&st>n.target?'over':''}">${fmt(st)}</b> · 전체 <b class="${tt>420?'over':''}">${fmt(tt)}</b> / 07:00 · ${run?'▶ 재는 중':'⏸ 멈춤(T)'} · ${document.body.classList.contains('full')?'전체판':'짧은 판'}(S)`}
function showLaps(){const el=document.getElementById('laps');if(el.style.display==='block'){el.style.display='none';return}
 const rows=[...laps,[i,slideT()]].filter(r=>r[1]>0).map(([k,s])=>`${String(k+1).padStart(2)} ${fmt(s)}  목표 ${N[k].target?fmt(N[k].target):'  -  '}`);
 el.textContent='장  걸림  목표\n'+rows.join('\n')+`\n합 ${fmt(total())} / 07:00`;el.style.display='block'}
addEventListener('keydown',e=>{const k=e.key;
 if(/^[0-9]$/.test(k)){numBuf+=k;clearTimeout(numT);numT=setTimeout(()=>{numBuf=''},2000);return}
 if(k==='Enter'&&numBuf){go(Math.min(S.length,parseInt(numBuf))-1);numBuf='';e.preventDefault();return}
 if(['ArrowRight','PageDown',' ','Enter'].includes(k)){go(i+1);e.preventDefault()}
 else if(['ArrowLeft','PageUp','Backspace'].includes(k)){go(i-1);e.preventDefault()}
 else if(k==='Home')go(0);else if(k==='End')go(8);
 else if(k==='n'||k==='N'){document.getElementById('notes').classList.toggle('on');fit()}
 else if(k==='s'||k==='S'){document.body.classList.toggle('full');tick()}
 else if(k==='t'||k==='T'){if(run){acc+=now()-t0;slideAcc+=now()-slideStart;run=false}else{t0=now();slideStart=now();run=true}tick()}
 else if(k==='r'||k==='R'){run=false;acc=0;slideAcc=0;laps=[];tick()}
 else if(k==='l'||k==='L')showLaps();
 else if(k==='f'||k==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}});
document.getElementById('stage').addEventListener('click',e=>{if(e.target.closest('#notes'))return;go(e.clientX>innerWidth/2?i+1:i-1)});
if(location.search.includes('notes'))document.getElementById('notes').classList.add('on');
addEventListener('resize',fit);S[i].classList.add('cur');fit();draw();setInterval(tick,250);
"""

CSS += EXTRA_CSS.replace("ACCENT", ACCENT).replace("INK", INK).replace("SUB", SUB).replace("LINE", LINE)

stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
page = f"""<!DOCTYPE html>
<html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{T['page_title']}</title>
<!-- 초안 · 팀 확인 전 · 만든 때 {stamp} · 화면 = 해외발표_7분_화면구성_v3_261217.md · 노트 = {(SCRIPT_KO if LANG == 'ko' else SCRIPT_EN).name} · 다시 만들기 = 덱만들기_해외발표.py{' --ko' if LANG == 'ko' else ''} -->
<style>{CSS}</style></head>
<body><div id="stage"><div id="deck">{''.join(SLIDES)}</div></div>
<div id="notes"><div id="nbar"></div><div id="nhead" style="font-weight:700"></div><div id="nko"></div><div id="ntext"></div></div>
<div id="laps"></div><div id="help">→/Space 다음 · ← 이전 · 숫자+Enter 그 장으로 · N 노트 · S 짧은/전체 · T 타이머 · R 처음 · L 장별 기록 · F 전체 화면</div>
<script>const NOTES={json.dumps(notes, ensure_ascii=False)};const TL={json.dumps(T['tl'], ensure_ascii=False)};{JS}</script></body></html>"""
OUT.write_text(page, encoding="utf-8")
print(OUT.name, LANG, len(page), "bytes ·", "영어 짧은 판 합", sum(n["short"] for n in notes), "단어 · 목표 합", sum(n["target"] for n in notes), "초")
