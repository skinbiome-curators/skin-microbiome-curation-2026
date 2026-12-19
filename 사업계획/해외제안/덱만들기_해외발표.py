# -*- coding: utf-8 -*-
"""해외 발표 덱(HTML 한 파일) 만들기 — 싱가포르 사업 피칭 9장(덱 v9 · 대본 v3 · 판 번호는 고칠 때마다 +1).

화면 디자인 = 박세준 개선버전(해외발표_덱_개선버전_한국어_261219.html · 커밋 61e69a8 · 12/19 정리로 지움 — git 이력)을 옮김(12/19 팀 결정) · 글꼴 · 삽화 = 덱_자료/ (글꼴은 덱마다 쓰인 글자만 잘라 넣음).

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
화면 규칙은 대본 v3 끝 «화면 규칙 R1–R13»(12/19 화면구성 v3 에서 옮김) 그대로: 장마다 결론 제목 · 강조색 한 곳 · 그림 하나 · 화면 글 25단어 안팎 · 화면 말 = 대본 말.
옛 덱 v1(전문가 대상 9장)은 이 스크립트의 git 이력으로 다시 만들 수 있다(커밋 bd37c3a).
덱 조작: (주소 끝에 ?notes) → / Space 다음 · ← 이전 · N 노트 · S 짧은 판/전체판 · T 연습 타이머 · R 처음부터 · L 장별 기록 · F 전체 화면.
"""
import base64, html, io, json, re, sys, datetime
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
        c_title="A <em>pre-sequencing check</em> protects microbiome studies",
        c_lines=["The mistake: each group you compare is sequenced on its own run",
                 "The fix: a pre-sequencing check"],
        c_ask="Ask: could it help your next study?",
        c_ed=("Microbiome research", "[Team name] · Dong-eui University, Korea"),
        people=[("Soomi Jang", "research &amp; business plan"), ("Seungmin Lee", "presenter"), ("Sejun Park", "Q&amp;A")],
        alt_hero="Illustration of skin bacteria", alt_hand="Illustration of a gloved hand checking an allocation table",
        s2_title="In large studies, each group you compare can end up on <em>its own run</em>",
        s2=[("GLOW, Singapore", "6,000+", "participants", "IMH · TTSH · NHG Polyclinics"),
            ("Asian Skin Microbiome Programme", "Thousands", "of people", "healthy Singaporeans"),
            ("Korea's national programme", "15,000+", "records", "next-phase target")],
        s2_gap="→ many sequencing runs", s2_tag="A*STAR GIS (2025) · A*STAR (2022) · KDCA (2026)",
        s3_title="We cannot tell the product effect from the run effect", s3_before="Before (week 0)", s3_after="After (week 4)",
        s3_n="25 samples", s3_conf="confounded",
        s3_take="of the variation across all 75 samples (weeks 0, 2, 4) — explained by time point and run together",
        s3_tag="PERMANOVA R², Bray–Curtis · published skincare trial · ENA PRJEB44885",
        s4_title="Tools help plan the layout, but we found none that checks the actual run allocation",
        s4_h=["Existing approach", "What it does"],
        s4=[("Batch correction", "after sequencing — cannot fix a confounded design"),
            ("External quality assessment", "lab performance — not study design"),
            ("Reporting guidelines", "STORMS · STREAMS — report after the fact"),
            ("Randomisation tools", "OSAT · Omixer — plan a layout")],
        s4_gap="Checking which samples go on which run", s4_gap_p="the lab's actual allocation, before sequencing — not found in our search",
        s5_title="The allocation table gives a verdict before sequencing", weeks=["Week 0", "Week 2", "Week 4"],
        chips=["✓ Single run", "✓ Balanced", "△ Partially confounded", "✗ Confounded", "? Cannot check"], s5_cap="Verdict · the trial on slide 3",
        s5_verdict="Confounded", s5_why="Each run held samples from one time point only.",
        s5_unit="ENA PRJEB44885 · numbers = samples on each run",
        s6_title="23 of 48 skin studies have no run information in their public files", s6_leg="? Cannot check — no run information in public files (23)",
        s6_of=" / 48", s6_p="no run information in public files — cannot check",
        s6_line="Product trials we could check: 1&nbsp;of&nbsp;4&nbsp;confounded, 1&nbsp;partially&nbsp;confounded",
        s6_next="→ So our first step: the run record form",
        s7_title="Teams that outsource sequencing need it most",
        s7=[("box", "Outsourced sequencing", "AMILI: hundreds to thousands of samples a month"),
            ("hospital", "Hospital research cohorts", ""),
            ("gov", "National quality programmes", "")],
        s7_offer="Free: run record form and pre-sequencing check &nbsp;·&nbsp; <b>Paid, per study: post-sequencing report</b>",
        s8_title="We have already tested the check on 48 studies with public data",
        s8=[("Run numbers", "read from raw data files"), ("Verdict rules", "set in advance"),
            ("A confounded design", "found in a published trial")],
        s9_title="Could this help<br>your next study?",
        s9_concl="Record and check run allocation before sequencing.",
        s9_q="Who decides run allocation in your studies, and is it recorded?",
        s9_try="Run the free pre-sequencing check with us — your first post-sequencing report is on us.", s9_contact="[contact]",
        b1_title="What the trial reported, and which runs it used",
        b1_q="“the skincare product appears to regulate the skin microbiome composition”",
        b1_concl="We cannot tell product from run. We are not saying the result is wrong.",
        b1_cols=["", "Week 0", "Week 2", "Week 4"], b1_runrow=("Sequencing run", "run 242", "runs 241, 244", "run 243"),
        b1_cite="Hwang et al. 2021 · PMC8494714 · runs: ENA PRJEB44885",
        b3_title="Sources for the Singapore figures",
        b3_h=["Subject", "What we checked", "Source"],
        b3=[("GLOW", "over 6,000 participants via IMH, TTSH, NHG Polyclinics", "A*STAR GIS press release", "10 Oct 2025"),
            ("Asian Skin Microbiome Programme", "samples from thousands of healthy Singaporeans", "A*STAR", "9 Feb 2022"),
            ("AMILI", "hundreds to thousands of samples a month; sequencing by external partners", "AWS blog", "30 Jan 2023"),
            ("Clinical laboratories", "EQA results reviewed by the clinical governance officer; research-only labs need no licence", "MOH FAQ", "13 Jan 2026")],
        a_strip="Backup · Project",
        a0_title="Public data showed the gap sits before sequencing",
        a0=[("Data", "48 skin studies with public data · 1 skincare trial (25 people × 3 time points = 75 samples)"),
            ("Finding", "Week 0: all 25 on run 242 · Week 4: all 25 on run 243 · 23 of 48: no run information in public files"),
            ("Gap", "We found no check of the lab's actual run allocation before sequencing"),
            ("Our check", "Allocation table · run record form · test dataset")],
        a0_lim="Limitation: small numbers, public data only.",
        a1_title="Guidelines ask authors to report batch steps, but set no check before sequencing",
        a1=[("STORMS 4.13", "report the steps taken so batch effects do not overlap with exposures or outcomes"),
            ("STREAMS 6.6", "report anticipated or potential batch effects"),
            ("Batch correction", "not as effective when batch effects are confounded with biology — Gibbons 2018 · Foxx 2025"),
            ("Quality assessment", "reference reagents and EQA check lab performance on known samples — not study design"),
            ("Randomisation tools", "OSAT (since 2012) · Omixer (since 2020) plan a balanced sample layout — checking the allocation a lab actually makes is not described")],
        a1_lim="Limitation: not found in our search — not proof that none exists.",
        a2_title="45.7% is time and run together, not run alone",
        a2_h=["Distance", "Time point (and run)", "Subject"],
        a2_r=[("Bray–Curtis", "45.7%", "39.8%"), ("CLR (Aitchison)", "25.7%", "35.2%"),
              ("Bray–Curtis, without six genera prevalent only at week 0", "12.8%", "64.1%"),
              ("Bray–Curtis, week 0 vs week 4 only (50 samples)", "49.8%", "38.7%")],
        a2_tag="PERMANOVA R² · 9,999 permutations — time point shuffled within subject, subject within time point",
        a2_extra="Week 0 stands apart under all three distances: week 0 vs week 2 or 4, R² 0.12–0.56 · week 2 vs 4, 0.02–0.03",
        a2_lim="Limitation: an effect size, not a cause — product, time and run cannot be separated. Week-0 samples are also more alike (distance to centroid 0.17 vs 0.34–0.38), which adds to R².",
        a3_title="Runs come from raw file headers, not the table",
        a3_hdr_lab="One raw header (week 0) — instrument : <b>run</b> : flow cell",
        a3_rows=[("Raw FASTQ headers (ENA)", "→ run number → allocation: week 0 = run 242 (25/25) · week 4 = run 243 (25/25)"),
                 ("Processed genus table (supplied, from our university course)", "→ size of the difference (PERMANOVA)")],
        a3_extra="Mean reads per sample also differed by run: 30,586 · 25,053 · 49,673 (weeks 0 · 2 · 4)",
        a3_lim="Limitation: a run is only part of a batch; extraction and PCR batches are not visible.",
        a4_title="Four trials show it happens, not how often",
        a4_rows=[("48 skin studies with public data", "23 with no run information in public files"),
                 ("4 checkable product trials", "1 confounded · 1 partially confounded · 2 single run"),
                 ("Verdict rules", "set in advance")],
        a4_lim="Limitation: we searched titles only, so we may have missed studies — we do not claim it is common.",
        a5_title="Our evidence is limited, public, and covers runs only",
        a5=["Small numbers: one confounded trial; 4 checkable product trials",
            "Public data only; we searched titles only, so we may have missed studies",
            "A run is only part of a batch — extraction and PCR batches are not visible",
            "The trial's genus table came processed (from our university course); we read only the run numbers ourselves",
            "The trial had no control group, so time was already mixed with the product — the run is one more confounder",
            "In the trial, product and run cannot be separated — we are not saying the published result is wrong",
            "Demand in Singapore not yet confirmed — that is why we ask"],
        p_strip="Backup · Business",
        p_title="The form and check are free; we charge for the post-sequencing report",
        p=[("Run record form", "free"), ("Pre-sequencing check", "free — anyone can run it"),
           ("Post-sequencing report", "per study · contaminant screening and batch-effect assessment, actual runs vs plan, statistics, write-up · price set with first partners · first study free")],
        p_note="Signal: one Korean testing company valued post-sequencing checks, statistics and efficacy write-up at ₩1–2 million per study (≈ US$740–1,490 · ECB 17 Dec 2026) — one company answering a hypothetical question",
        p_lim="Hypothesis — no paying customer yet. AI can already run the check (one test), and free tools (OSAT, Omixer) plan layouts — so we charge for neither.",
        p_calc="Rough maths: two people ≈ ₩211 million a year → about 140 reports at ₩1.5 million — so public contracts must come next (assumptions)",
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
        c_title="<em>시퀀싱 전 점검</em>이 마이크로바이옴 연구를 지킨다",
        c_lines=["비교할 집단마다 시퀀싱 런이 따로 정해지면, 제품 효과와 런 효과를 가를 수 없습니다.",
                 "시퀀싱 전에 런 배정을 점검하면 이 문제를 막을 수 있습니다."],
        c_ask="여러분의 다음 연구에 도움이 될까요?",
        c_ed=("마이크로바이옴 연구", "[팀 이름] · 동의대학교"),
        people=[("장수미", "조사·사업계획"), ("이승민", "발표"), ("박세준", "질의응답")],
        alt_hero="피부 미생물을 그린 삽화", alt_hand="배정표를 점검하는 손을 그린 삽화",
        s2_title="큰 연구에서는 비교할 집단마다 <em>런이 따로</em> 정해질&nbsp;수&nbsp;있다",
        s2=[("싱가포르 GLOW", "6,000", "명 이상", "IMH · TTSH · NHG 폴리클리닉"),
            ("아시아 피부 마이크로바이옴 프로그램", "수천", "명", "건강한 싱가포르인"),
            ("한국 국가 마이크로바이옴 사업", "15,000", "건 이상", "다음 단계 목표")],
        s2_gap="→ 여러 시퀀싱 런", s2_tag="A*STAR GIS (2025) · A*STAR (2022) · 질병관리청 (2026)",
        s3_title="제품 효과와 런 효과를 가를 수 없다", s3_before="사용 전 (0주)", s3_after="사용 후 (4주)",
        s3_n="시료 25", s3_conf="교란",
        s3_take="0 · 2 · 4주 시료 75개 전체의 군집 변동 가운데 시점과 런이 함께 설명하는 몫",
        s3_tag="PERMANOVA R², Bray–Curtis · 공개된 스킨케어 시험 · ENA PRJEB44885",
        s4_title="배정을 짜 주는 도구는 있지만, 실제 런 배정을 점검하는 방법은 찾지&nbsp;못했다",
        s4_h=["기존 방법", "하는 일"],
        s4=[("배치 보정", "시퀀싱 뒤 — 교란된 설계는 못 고침"),
            ("외부정도관리", "검사실 성능 — 연구 설계는 대상 아님"),
            ("보고 지침", "STORMS · STREAMS — 끝난 뒤 보고"),
            ("무작위 배정 도구", "OSAT · Omixer — 시료 배열(layout)을 짬")],
        s4_gap="어떤 시료가 어떤 런에 들어가는지 점검", s4_gap_p="실험실이 실제로 정한 배정을 시퀀싱 전에 — 우리가 찾아본 범위에는 없음",
        s5_title="배정표가 시퀀싱 전에 판정을 낸다", weeks=["0주", "2주", "4주"],
        chips=["✓ 단일 런", "✓ 균형", "△ 부분 교란", "✗ 교란", "? 확인 불가"], s5_cap="판정 · 3장의 시험",
        s5_verdict="교란", s5_why="각 런에 한 시점의 시료만 들어갔다.",
        s5_unit="ENA PRJEB44885 · 숫자 = 런마다 들어간 시료 수",
        s6_title="공개 피부 연구 48건 중 23건은 공개 파일에 런 정보가 없었다", s6_leg="? 확인 불가 — 공개 파일에 런 정보 없음 (23)",
        s6_of=" / 48건", s6_p="공개 파일에 런 정보가 없어 확인&nbsp;불가",
        s6_line="점검할 수 있었던 제품 시험 4건: 교란 1 · 부분 교란 1",
        s6_next="→ 그래서 첫 단계는 런 기록 양식",
        s7_title="외부 시퀀싱 업체에 맡기는 팀에 가장 필요하다",
        s7=[("box", "외부 시퀀싱 위탁", "AMILI: 한 달 수백–수천 시료"),
            ("hospital", "병원 연구 코호트", ""),
            ("gov", "국가 정도관리 사업", "")],
        s7_offer="무료: 런 기록 양식 · 시퀀싱 전 점검 &nbsp;·&nbsp; <b>연구 한 건마다 유료: 시퀀싱 뒤 분석 보고서</b>",
        s8_title="우리는 이미 공개 자료가 있는 연구 48건으로 점검을 시험해&nbsp;봤다",
        s8=[("런 번호", "원자료 파일 헤더에서 읽음"), ("판정 규칙", "미리 정함"),
            ("교란된 설계", "발표된 시험에서 찾음")],
        s9_title="여러분의 다음 연구에<br>도움이 될까요?",
        s9_concl="시퀀싱 전에 런 배정을 기록하고 점검하세요.",
        s9_q="여러분의 연구에서는 누가 런 배정을 정하나요? 그 배정은 기록해 두나요?",
        s9_try="무료 시퀀싱 전 점검을 저희와 함께 해 보세요 — 첫&nbsp;연구의 분석 보고서도 무료입니다.", s9_contact="[연락처]",
        b1_title="시험이 보고한 변화와 실제 런 배정",
        b1_q="“스킨케어 제품이 피부 마이크로바이옴 구성을 조절하는 것으로 보인다” (원문 번역)",
        b1_concl="제품과 런을 가를 수 없다. 결과가 틀렸다고 말하지는 않는다.",
        b1_cols=["구분", "0주", "2주", "4주"], b1_runrow=("시퀀싱 런", "run 242", "run 241, 244", "run 243"),
        b1_cite="Hwang 외 2021 · PMC8494714 · 런: ENA PRJEB44885",
        b3_title="싱가포르 숫자의 출처",
        b3_h=["대상", "확인한 내용", "출처"],
        b3=[("GLOW", "IMH · TTSH · NHG 폴리클리닉을 통해 6,000명 이상 모집", "A*STAR GIS 보도자료", "2025-10-10"),
            ("아시아 피부 마이크로바이옴 프로그램", "건강한 싱가포르인 수천 명의 시료 수집", "A*STAR", "2022-02-09"),
            ("AMILI", "한 달 수백–수천 시료 · 시퀀싱은 외부 시퀀싱 업체", "AWS 블로그", "2023-01-30"),
            ("임상 검사실", "외부정도관리 결과를 임상 책임자가 검토 · 연구 전용 검사실은 면허 필요 없음", "보건부 FAQ", "2026-01-13")],
        a_strip="예비 · 프로젝트",
        a0_title="공개 자료가 보여 준 빈칸은 시퀀싱 전에 있다",
        a0=[("자료", "공개 자료가 있는 피부 연구 48건 · 스킨케어 시험 1건(25명&nbsp;×&nbsp;3시점 = 시료&nbsp;75)"),
            ("발견", "0주 25개 모두 run 242 · 4주&nbsp;25개 모두 run 243 · 48건 중 23건은 공개 파일에 런 정보 없음"),
            ("빈칸", "실험실이 실제로 정한 런 배정을 시퀀싱 전에 점검하는 방법은 찾지 못함"),
            ("우리 점검", "배정표 · 런 기록 양식 · 시험용 가상 데이터")],
        a0_lim="한계: 건수가 적고 공개 자료만 썼다.",
        a1_title="지침은 배치 효과를 막은 조치를 보고하게 할 뿐, 점검 절차는 정하지 않는다",
        a1=[("STORMS 4.13", "배치 효과가 노출 · 결과와 겹치지 않게 한 조치를 보고"),
            ("STREAMS 6.6", "예상되는 배치 효과를 보고"),
            ("배치 보정", "배치가 생물학적 신호와 교란되면 잘 듣지 않음 — Gibbons 2018 · Foxx 2025"),
            ("정도관리", "표준물질 · 외부정도관리는 알려진 시료로 검사실 성능을 봄 — 연구 설계는 대상 아님"),
            ("무작위 배정 도구", "OSAT(2012~) · Omixer(2020~)는 시료 배열(layout)을 고르게 짜 줌 — 실험실이 실제로 정한 배정을 점검한다는 설명은 없음")],
        a1_lim="한계: 찾아본 범위에서 없었을 뿐 — 없다는 증명은 아님.",
        a2_title="45.7%는 런만이 아니라 시점과 런을 합친 값이다",
        a2_h=["거리 척도", "시점 · 런", "피험자"],
        a2_r=[("Bray–Curtis", "45.7%", "39.8%"), ("CLR (Aitchison)", "25.7%", "35.2%"),
              ("Bray–Curtis, 0주에만 많은 6개 속을 뺌", "12.8%", "64.1%"),
              ("Bray–Curtis, 0주와 4주만 (시료 50)", "49.8%", "38.7%")],
        a2_tag="PERMANOVA R² · 순열 9,999회 — 시점은 피험자 안에서, 피험자는 시점 안에서 섞음",
        a2_extra="0주는 세 거리 척도 모두에서 뚜렷이 구분된다: 0주↔2 · 4주 R² 0.12–0.56 · 2주↔4주 0.02–0.03",
        a2_lim="한계: 크기일 뿐 원인이 아니다 — 제품 · 시점 · 런을 가를 수 없다. 0주 시료끼리 더 비슷해서(중심까지 거리 0.17 대 0.34–0.38) R² 가 커진 몫도 있다.",
        a3_title="런은 표가 아니라 원자료 헤더에서 읽었다",
        a3_hdr_lab="원자료 헤더 한 줄(0주) — 장비 : <b>런</b> : 플로셀",
        a3_rows=[("원자료 FASTQ 헤더 (ENA)", "→ 런 번호 → 배정: 0주 = run 242 (25/25) · 4주 = run 243 (25/25)"),
                 ("처리된 속 수준 표 (수업 제공 자료)", "→ 차이의 크기 (PERMANOVA)")],
        a3_extra="시료당 평균 리드 수도 런마다 달랐다: 30,586 · 25,053 · 49,673 (0 · 2 · 4주)",
        a3_lim="한계: 런은 배치의 일부 — 추출 · PCR 배치는 보이지 않는다.",
        a4_title="시험 4건으로는 일어난다는 것만 알 수 있고, 얼마나 잦은지는 모른다",
        a4_rows=[("공개 자료가 있는 피부 연구 48건", "23건은 공개 파일에 런 정보 없음"),
                 ("점검 가능한 제품 시험 4건", "교란 1 · 부분 교란 1 · 단일 런 2"),
                 ("판정 규칙", "미리 정함")],
        a4_lim="한계: 제목으로만 찾아 빠진 연구가 있을 수 있다 — 흔하다고 주장하지 않는다.",
        a5_title="우리 근거는 적고, 공개 자료뿐이며, 런만 다룬다",
        a5=["건수가 적다: 교란 시험 1건 · 점검 가능한 제품 시험 4건",
            "공개 자료만 썼고, 제목으로만 찾아 빠진 연구가 있을 수 있다",
            "런은 배치의 일부 — 추출 · PCR 배치는 보이지 않는다",
            "시험의 속 수준 표는 처리된 채로 받았다(수업 제공 자료) — 우리가 직접 읽은 것은 런 번호",
            "원 시험은 대조군 없는 전후 비교 — 시간과 제품은 원래 섞여 있고, 런은 그 위에 더해진 교란",
            "그 시험에서 제품과 런을 가를 수 없다는 데까지만 말한다 — 발표된 결과가 틀렸다는 뜻은 아니다",
            "싱가포르 수요는 아직 확인 전 — 그래서 여쭙는다"],
        p_strip="예비 · 사업",
        p_title="양식과 점검은 무료, 시퀀싱 뒤 분석 보고서는 유료",
        p=[("런 기록 양식", "무료"), ("시퀀싱 전 점검", "무료 — 누구나 할 수 있음"),
           ("시퀀싱 뒤 분석 보고서", "연구 한 건마다 · 오염 · 배치 점검 · 실제 런과 계획 대조 · 통계 · 정리 · 값은 첫 파트너와 · 첫&nbsp;연구 무료")],
        p_note="신호: 한국 시험기관 한 곳은 시퀀싱 뒤 점검 · 통계 · 효능 정리에 연구 한 건 100만–200만 원(≈ US$740–1,490 · 유럽중앙은행 2026-12-17)을 낼 만하다고 답함 — 가정형 질문에 한 곳이 답함",
        p_lim="가설 — 아직 돈을 낸 고객 없음. 점검은 AI도 해냈고(시험 하나), 시료 배열은 무료 도구(OSAT · Omixer)가 짜 준다 — 그래서 둘 다 돈을 받지 않는다.",
        p_calc="어림셈: 2명 인건비 ≈ 연 2.1억 원 → 보고서 한 건 150만 원이면 연 약 140건 — 다음 수입원은 공공 계약(가정)",
        f_title="런 기록 양식은 시료마다 한 줄을 적는다",
        f_h=["시료", "시점", "장비", "런", "플로셀", "시퀀싱 날짜", "같은 런 대조 시료"],
        f_r=[("ERR5924097", "0주", "M04177", "242", "000000000-CW4R9", "—", "공개 파일에 없음"),
             ("ERR5924103", "2주", "M04177", "241", "000000000-CW4RL", "—", "공개 파일에 없음"),
             ("ERR5924147", "4주", "M04177", "243", "000000000-J2766", "—", "공개 파일에 없음")],
        f_note="스킨케어 시험의 원자료로 채움 · — = 공개 파일에 없음 · 전체 양식에는 시퀀싱 업체 · 레인 · 추출 · PCR 배치도 적음",
        page_title="시퀀싱 전 점검이 마이크로바이옴 연구를 지킨다 — 한국어 이해용 초안", tl="영어 발표 기준 ",
    ),
}
T = TXT[LANG]


ASSET = HERE / "덱_자료"


def head(k, n):
    nav = "".join(f'<span class="{"on" if j == k else ""}">{x}</span>' for j, x in enumerate(T["strip"]))
    return f'<header><nav>{nav}</nav><b>{n:02d} <small>/ 09</small></b></header>'


def people():
    return '<div class="people">' + "".join(f"<span><b>{a}</b> {b}</span>" for a, b in T["people"]) + "</div>"


def samples(filled):
    return f'<div class="samples{"" if filled else " open"}" aria-hidden="true">' + "<i></i>" * 25 + "</div>"


def metric(lab, big, unit, desc):
    w = "" if big[:1].isdigit() else ' class="w"'
    return f'<div><p>{lab}</p><strong{w}>{big}<small>{unit}</small></strong><p>{desc}</p></div>'


def matrix():
    runs = ["run 241", "run 242", "run 243", "run 244"]
    cells = {(0, 1): 25, (1, 0): 22, (1, 3): 3, (2, 2): 25}
    w = T["weeks"]
    out = [f'<table class="matrix" aria-label="{w[0]}: run 242 (25) · {w[1]}: run 241 (22), run 244 (3) · {w[2]}: run 243 (25)">'
           '<thead><tr><th></th>' + "".join(f"<th>{r}</th>" for r in runs) + "</tr></thead><tbody>"]
    for i, wk in enumerate(w):
        out.append(f"<tr><th>{wk}</th>" + "".join(f"<td>{cells.get((i, j), '')}</td>" for j in range(4)) + "</tr>")
    return "".join(out) + "</tbody></table>"


def verdicts():
    return '<div class="verdicts">' + "".join(f"<b>{c}</b>" if k == 3 else f"<span>{c}</span>" for k, c in enumerate(T["chips"])) + "</div>"


def waffle():
    return f'<div class="waffle" role="img" aria-label="48 · {T["s6_leg"]}">' + '<i class="miss"></i>' * 23 + "<i></i>" * 25 + "</div>"


def th_rows(rows):
    return "".join(f"<tr><th>{a}</th><td>{b}</td></tr>" for a, b in rows)


BADGE = f'<p class="badge">{T["badge"]}</p>' if T["badge"] else ""
METRICS = "".join(metric(*m) for m in T["s2"])
USES = "".join(f'<div><div class="art {c}" aria-hidden="true"></div><h2>{t}</h2><p>{x}</p></div>' for c, t, x in T["s7"])
STEPS = "".join(f"<div><h2>{a}</h2><p>{b}</p></div>" for a, b in T["s8"])
SLIDES = [
    f'''<section class="slide cover">
<div class="hero art" role="img" aria-label="{T['alt_hero']}"></div>
<div class="edition">{T['c_ed'][0]} <span>{T['c_ed'][1]}</span></div>
<h1>{T['c_title']}</h1>
<p class="lead">{T['c_lines'][0]}<br>{T['c_lines'][1]}</p>
<p class="invite">{T['c_ask']}</p>
{people()}{BADGE}</section>''',
    f'''<section class="slide scale">{head(0, 2)}
<h1>{T['s2_title']}</h1>
<div class="metrics">{METRICS}</div>
<p class="runs">{T['s2_gap']}</p>
<footer>{T['s2_tag']}</footer></section>''',
    f'''<section class="slide compare">{head(0, 3)}
<h1>{T['s3_title']}</h1>
<div class="pair" role="img" aria-label="{T['s3_before']}: run 242 (25) · {T['s3_after']}: run 243 (25)">
<div class="group">{samples(True)}<div><p>{T['s3_before']}</p><strong>run 242</strong><p>{T['s3_n']}</p></div></div>
<em>≠<span>{T['s3_conf']}</span></em>
<div class="group">{samples(False)}<div><p>{T['s3_after']}</p><strong>run 243</strong><p>{T['s3_n']}</p></div></div>
</div>
<div class="take"><strong>45.7%</strong><p>{T['s3_take']}</p></div>
<footer>{T['s3_tag']}</footer></section>''',
    f'''<section class="slide gap">{head(0, 4)}
<h1>{T['s4_title']}</h1>
<div class="split"><table><thead><tr><th>{T['s4_h'][0]}</th><th>{T['s4_h'][1]}</th></tr></thead><tbody>{th_rows(T['s4'])}</tbody></table>
<div class="gaptext"><h2>{T['s4_gap']}</h2><p>{T['s4_gap_p']}</p></div></div></section>''',
    f'''<section class="slide allocation">{head(1, 5)}
<h1>{T['s5_title']}</h1>
<div class="result">{matrix()}
<div><p class="case">{T['s5_cap']}</p><h2><span>✗</span> {T['s5_verdict']}</h2><p>{T['s5_why']}</p></div></div>
{verdicts()}
<footer>{T['s5_unit']}</footer></section>''',
    f'''<section class="slide audit">{head(1, 6)}
<h1>{T['s6_title']}</h1>
<div class="auditview">{waffle()}<div><strong>23<small>{T['s6_of']}</small></strong><p>{T['s6_p']}</p></div></div>
<div class="below"><span>{T['s6_line']}</span><b>{T['s6_next']}</b></div></section>''',
    f'''<section class="slide audience">{head(2, 7)}
<h1>{T['s7_title']}</h1>
<div class="uses">{USES}</div>
<div class="below">{T['s7_offer']}</div></section>''',
    f'''<section class="slide sequence">{head(2, 8)}
<h1>{T['s8_title']}</h1>
<div class="timeline">{STEPS}</div>
{people()}</section>''',
    f'''<section class="slide ask">{head(3, 9)}
<div class="art hand" role="img" aria-label="{T['alt_hand']}"></div>
<h1>{T['s9_title']}</h1>
<p>{T['s9_q']}</p>
<p class="try">{T['s9_try']}</p>
<footer>{T['s9_contact']}</footer></section>''',
]

PITCH = "--pitch" in sys.argv  # 피칭판: Ref1 · Ref2 만
LITE = "--lite" in sys.argv  # 학술 예비 축소판: R0 · P · F · Ref1 · R2 · R5 · Ref2


def bk(label, title, body):
    return f'<section class="slide backup"><header><strong>{label}</strong><b>@CODE@</b></header>\n<h1>{title}</h1>{body}</section>'


def lim(k):
    return f'<p class="lim">{T[k + "_lim"]}</p>'


def kv(rows):
    return '<table class="kv"><tbody>' + th_rows(rows) + "</tbody></table>"


R0_FLOW = '<div class="flow4">' + "".join(
    f'<div class="{"gapc" if n == 2 else ""}"><p>{a}</p><span>{b}</span></div>' for n, (a, b) in enumerate(T["a0"])) + "</div>"
R2_TB = ('<table class="num"><thead><tr>' + "".join(f"<th>{h}</th>" for h in T["a2_h"]) + "</tr></thead><tbody>"
         + "".join(f"<tr><th>{a}</th><td>{('<em>' + b + '</em>') if n == 0 else b}</td><td>{c}</td></tr>"
                   for n, (a, b, c) in enumerate(T["a2_r"])) + "</tbody></table>")
R3_BODY = (f'<p class="hdrlab">{T["a3_hdr_lab"]}</p><p class="hdr">@ERR5924097.1 M04177:<b>242</b>:000000000-CW4R9:1:1101:10009:15073/1</p>'
           + kv(T["a3_rows"]) + f'<p class="extra">{T["a3_extra"]}</p>')
P_FLOW = '<div class="flow3">' + "".join(
    f'<div class="{"paid" if n == 2 else ""}"><p>{a}</p><span>{b}</span></div>' for n, (a, b) in enumerate(T["p"])) + "</div>"
F_TB = ('<table class="form"><thead><tr>' + "".join(f"<th>{h}</th>" for h in T["f_h"]) + "</tr></thead><tbody>"
        + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in x) + "</tr>" for x in T["f_r"]) + "</tbody></table>")
RUNROW = "".join((f"<th>{x}</th>" if n == 0 else f"<td>{x}</td>") for n, x in enumerate(T["b1_runrow"]))
REF1 = (f'<blockquote>{T["b1_q"]}<cite>{T["b1_cite"]}</cite></blockquote>'
        '<table class="num"><thead><tr>' + "".join(f"<th>{h}</th>" for h in T["b1_cols"]) + "</tr></thead><tbody>"
        "<tr><th><i>Cutibacterium</i></th><td>10.01%</td><td>19.61%</td><td>26.41%</td></tr>"
        "<tr><th><i>Staphylococcus</i></th><td>6.08%</td><td>19.59%</td><td>14.62%</td></tr>"
        f'<tr class="run">{RUNROW}</tr></tbody></table><p class="concl">{T["b1_concl"]}</p>')
REF2 = ('<table class="refs"><thead><tr>' + "".join(f"<th>{h}</th>" for h in T["b3_h"]) + "</tr></thead><tbody>"
        + "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c}<small>{d}</small></td></tr>" for a, b, c, d in T["b3"]) + "</tbody></table>")

BK = {
    "R0": bk(T["a_strip"], T["a0_title"], R0_FLOW + lim("a0")),
    "R1": bk(T["a_strip"], T["a1_title"], kv(T["a1"]) + lim("a1")),
    "R2": bk(T["a_strip"], T["a2_title"], R2_TB + f'<p class="tag">{T["a2_tag"]}</p><p class="extra">{T["a2_extra"]}</p>' + lim("a2")),
    "R3": bk(T["a_strip"], T["a3_title"], R3_BODY + lim("a3")),
    "R4": bk(T["a_strip"], T["a4_title"], kv(T["a4_rows"]) + lim("a4")),
    "R5": bk(T["a_strip"], T["a5_title"], '<ul class="list">' + "".join(f"<li>{x}</li>" for x in T["a5"]) + "</ul>"),
    "P": bk(T["p_strip"], T["p_title"], P_FLOW + f'<p class="note">{T["p_note"]}</p><p class="calc">{T["p_calc"]}</p><p class="lim">{T["p_lim"]}</p>'),
    "F": bk(T["p_strip"], T["f_title"], F_TB + f'<p class="note">{T["f_note"]}</p>'),
    "Ref1": bk(T["backup"], T["b1_title"], REF1),
    "Ref2": bk(T["backup"], T["b3_title"], REF2),
}
ORDER = ["Ref1", "Ref2"] if PITCH else ["R0", "P", "F", "Ref1", "R2", "R5", "Ref2"] if LITE else ["R0", "R1", "R2", "R3", "R4", "R5", "P", "F", "Ref1", "Ref2"]
SLIDES += [BK[k].replace("@CODE@", k) for k in ORDER]


KO = [
    "볼 것: 제목. 제품 이름은 ‘시퀀싱 전 점검(pre-sequencing check)’ 하나 — 배정표 · 런 기록 양식 · 시험용 가상 데이터는 그 안의 부품. 실수는 ‘집단마다 런이 따로 정해지는 것’(여러 런에 흩어지는 것 자체는 괜찮음 — 고르게 섞이면 ‘균형’). 요청 미리.",
    "볼 것: 오른쪽 아래 ‘→ 여러 시퀀싱 런’ → 그래서 비교할 집단마다 런이 따로 정해질 수 있다(제목). 숫자 단위: 참가자 · 사람 · 기록. 태아 오보는 줄일 후보(✂2). 모집 규모 · 목표 숫자는 원문, ‘여러 런’은 규모에서 나온 추론.",
    "볼 것: ≠ 아래 ‘교란(confounded)’ — 이 장에서 이름을 붙인다. 45.7 % 는 ‘차이’가 아니라 군집 ‘변동’의 몫(R²) · 원 시험은 대조군 없는 전후 비교(예비 R5). 0주 25 · 4주 25 모두 각각 한 런(75/75). 원 논문 결론은 예비 Ref1. 그림은 0주 · 4주만, 45.7 % 는 2주를 넣은 75개 전체(0주 · 4주만이면 49.8 % — R2).",
    "볼 것: 오른쪽 주황 글 = 어떤 시료가 어떤 런에 들어가는지 점검. ‘보정 불가’는 모든 런에 같은 대조 시료가 없을 때(E89). 마지막 줄 도구(OSAT · Omixer)는 ‘배치를 짜 주는 것’까지만 — 이미 정한 배정을 점검한다는 설명은 페이지에 없음(E180 · E181). 싱가포르 CGO 구절은 줄일 후보(✂3). ‘confounded’ 하나로 씀.",
    "볼 것: ✗ Confounded = 3장의 시험. 양식 · 시험용 데이터는 전체판에서만 말로(✂4).",
    "볼 것: 23칸(= 5장의 ‘확인 불가’) → 아래 줄 오른쪽 ‘그래서 첫 단계는 런 기록 양식’. 런 정보는 제출 경로(NCBI · Qiita)에서 지워지기도 한다 — 연구팀이 잃었다고 말하지 않는다(E104). 1 교란 · 1 부분 교란 · ‘흔하다’고 하지 않는다. 한 칸 = 연구 한 건.",
    "볼 것: 첫 칸(외부 시퀀싱 위탁) + 아래 사업 줄 — 양식 · 점검 무료 · 시퀀싱 뒤 분석 보고만 연구 단위 유료(12/19 팀 결정 · 가격은 질의응답 카드). AMILI 는 칭찬 · 사실만 — 그 회사의 배정 방식 · 교란 여부는 추정하지 않는다.",
    "볼 것: 런 번호 칸 — ‘왜 우리’의 근거(이미 48건으로 시험해 봤다 · 칸은 6장과 다른 근거: 헤더 · 규칙 · 교란 설계). 역할 줄을 ‘실제로 한 일’로 고칠지는 팀이 정함.",
    "볼 것: 강조된 줄 = 실제 요청(점검을 함께 · 첫 연구 분석 보고 무료 — 12/19 가격안 결정). 제목 질문은 대본 첫마디 · 결론 문장은 화면에 없이 말로만. 유료 약속 질문 아님.",
]
KO_BK = {
    "R0": "예비(학술 · 12/19 팀 결정 B안 = 학술 예비판) — ‘학생들이 무엇을 했나’에 30초로 답하는 한 장(팀원이 말한 학술 버전). 한계 한 줄 포함.",
    "R1": "예비(학술) — ‘원래 하는 일 아니냐 · 새로운가’. STORMS 4.13 · STREAMS 6.6 은 보고만(E160 · E161) · 보정 한계(E166 · E167) · 정도관리는 정확도(E169 · E170 · E173) · 배치를 짜 주는 도구는 있음(E180 OSAT · E181 Omixer — 실제 배정 점검은 설명 없음).",
    "R2": "예비(학술) — ‘45.7 % 는 런이냐 시점이냐’: 가를 수 없다는 것이 우리 주장 · 교란 판단은 배정(25/25 · 25/25)에서 나옴 · 45.7 % 는 크기일 뿐(E93 · E94) · 49.8 % · R² 범위는 `results/1_07_효능시험_점검/런효과_PERMANOVA_261209.json`. 2주 런 241 대 244 는 Bray–Curtis R² 0.045(p 0.34) · CLR 0.072(p 0.014) — 한쪽 3개라 힘이 약함.",
    "R3": "예비(학술) — ‘처리된 표로 런을 어떻게 알았나’: 런은 원자료 헤더(code 24 · 26 · 헤더는 12/17 다시 받은 ERR5924097) · 표는 크기에만 · 표 처리는 우리가 정하지 않음.",
    "R4": "예비(학술) — ‘얼마나 흔하냐’: 빈도는 말하지 않음 · 23/48 은 볼 수조차 없음 · 판정 규칙은 세어 보기 전에 고정(E103 · E104).",
    "R5": "예비(학술) — 한계 모음. 질문 전에 먼저 말해도 된다.",
    "P": "예비(사업) — ‘얼마냐 · 어떻게 돈을 버나’. 12/19 팀 결정: 양식 · 점검 무료 · 시퀀싱 뒤 분석 보고만 유료 · 신호는 E102(가정형 · 한 곳) · 질의응답 카드.",
    "F": "예비(사업) — ‘그 양식이 어떻게 생겼나’. 값은 07 원자료 헤더(12/17 다시 받음) · 날짜 · 대조는 공개 자료에 없음(E104 — 07 음성 대조 0).",
    "Ref1": "예비 — 질문이 나올 때만(12/18 팀 결정: 예비 장으로 둠 · 특정 회사 시험의 결론을 짚는 장). 원문 PMC8494714(재대조 ✅). 원 논문이 틀렸다고 말하지 않는다.",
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

CSS = """*{box-sizing:border-box}
:root{--ink:#161719;--muted:#596066;--accent:#cf4117;--line:#c7c9cb;--paper:#fff;--mono:Consolas,monospace}
html,body{margin:0;height:100%;overflow:hidden;background:#202124;color:var(--ink);font:500 26px/1.38 Deck,"Malgun Gothic","Segoe UI",sans-serif;letter-spacing:-.026em;word-break:keep-all;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html[lang=en] body{letter-spacing:-.012em}
h1,h2,h3,p,blockquote{margin:0}b,strong{font-weight:750}em{color:var(--accent);font-style:normal}
#stage{position:fixed;inset:0;display:grid;place-items:center;overflow:hidden;touch-action:pan-y pinch-zoom}
#deck{position:absolute;top:50%;left:50%;width:1280px;height:720px;transform:translate(-50%,-50%) scale(var(--k,1))}
.slide{display:none;position:absolute;inset:0;padding:38px 66px 44px;background:var(--paper);overflow:hidden}
.slide.cur{display:block}
header,.edition{display:flex;align-items:center;justify-content:space-between;height:40px;border-bottom:1.5px solid var(--line);padding-bottom:14px;font-size:20px;font-weight:720}
header nav{display:flex;gap:32px;color:#777d80;font-weight:520}
header .on{color:var(--ink);font-weight:810;position:relative}
header .on:after{content:"";position:absolute;bottom:-14px;left:0;right:0;border-bottom:4px solid}
header b{font-size:19px;letter-spacing:.04em;font-variant-numeric:tabular-nums}
header small{font-size:18px;color:var(--muted);font-weight:460}
h1{font-size:49px;letter-spacing:-.04em;line-height:1.2;font-weight:795;margin:40px 0 0;word-spacing:.045em}
html[lang=en] h1{font-size:46px;letter-spacing:-.025em;word-spacing:0}
footer,.people{position:absolute;left:66px;bottom:38px;font-size:20px;letter-spacing:-.015em;color:var(--muted);font-weight:480}
.people{display:flex;gap:34px;align-items:baseline;font-size:20px;letter-spacing:-.03em}
.people b{font-size:22px;color:var(--ink);margin-right:6px}
.art{background-repeat:no-repeat;background-position:center;background-size:contain}
.hero,.hand{position:absolute;pointer-events:none}
.hero{height:690px;mix-blend-mode:multiply;width:552px;right:34px;top:15px}
.edition{border:0;justify-content:flex-start;gap:24px;font-size:22px;letter-spacing:-.03em}
.edition span{font-size:20px;border-left:1px solid #aaa;color:var(--muted);font-weight:560;padding-left:24px}
.cover h1{margin-top:72px;font-size:73px;line-height:1.12;font-weight:830;letter-spacing:-.046em;max-width:660px;position:relative}
html[lang=en] .cover h1{font-size:62px;letter-spacing:-.035em;margin-top:60px}
.cover .lead{font-size:27px;line-height:1.46;margin-top:35px;max-width:640px;position:relative}
.cover .invite{font-size:27px;font-weight:740;margin-top:23px;position:relative}
.cover .people{border-top:1.5px solid var(--line);padding-top:17px;bottom:40px;max-width:600px;flex-wrap:wrap;row-gap:4px;column-gap:26px}
.badge{position:absolute;right:46px;bottom:40px;font-size:16px;color:var(--muted);background:#fff;border:1px solid var(--line);padding:4px 12px;letter-spacing:0}
.scale h1{font-size:56px;line-height:1.16}
html[lang=en] .scale h1{font-size:50px}
.metrics{display:grid;grid-template-columns:1fr 1.1fr 1fr;gap:32px;margin-top:64px}
.metrics>div{border-top:2px solid var(--ink);padding-top:18px}
.metrics p:first-child{font-size:23px;font-weight:670}
.metrics strong{display:block;font-size:80px;font-weight:760;line-height:1.12;letter-spacing:-.063em;margin:25px 0 19px}
.metrics strong.w{font-size:62px;letter-spacing:-.045em;margin:34px 0 25px}
.metrics small{font-size:31px;letter-spacing:-.045em;font-weight:670;margin-left:6px}
.metrics p:last-child{font-size:25px;line-height:1.35}
.scale .runs{position:absolute;right:66px;bottom:32px;font-size:30px;font-weight:780;letter-spacing:-.03em}
html[lang=en] .metrics small{display:block;margin:6px 0 0;font-size:27px;letter-spacing:-.02em}
html[lang=en] .metrics strong{margin-bottom:14px}
.pair{display:grid;grid-template-columns:1fr 170px 1fr;align-items:center;margin:66px 0 62px}
.group{display:flex;align-items:center;gap:35px;justify-content:center}
.samples{display:grid;grid-template-columns:repeat(5,23px);gap:10px}
.samples i{height:23px;border-radius:50%;background:var(--ink)}
.samples.open i{background:white;border:2.5px solid}
.group strong{font-size:59px;display:block;letter-spacing:-.052em;line-height:1.14;margin:8px 0 13px}
.group p:first-child{font-size:29px;font-weight:680}
.group p:last-child{font-size:23px}
.pair em{text-align:center;font-size:114px;line-height:1;font-weight:720}
.pair em span{display:block;font-size:26px;font-weight:780;letter-spacing:0;margin-top:2px}
.take{border-top:1.5px solid var(--line);display:flex;align-items:center;gap:43px;padding-top:26px}
.take strong{font-size:66px;letter-spacing:-.06em}
.take p{font-size:27px;line-height:1.44}
table{border-collapse:collapse;border-top:2px solid;border-bottom:1.5px solid var(--ink);width:100%;text-align:left;font-variant-numeric:tabular-nums}
th,td{padding:12px 14px;line-height:1.35}
th{font-weight:700}
thead th{font-size:22px;font-weight:650;border-bottom:1.5px solid var(--ink)}
tbody tr+tr{border-top:1px solid var(--line)}
.split,.result{display:grid;grid-template-columns:700px 1fr;align-items:center;gap:66px}
.split{margin-top:44px}
.split th:first-child{width:270px}
.split tbody tr{height:74px}
.split tbody th{font-size:24px}
.split td{font-size:24px}
.gaptext h2{font-size:48px;font-weight:785;line-height:1.17;letter-spacing:-.04em;color:var(--accent);margin-bottom:24px}
html[lang=en] .gaptext h2{font-size:42px;letter-spacing:-.025em}
.gaptext p,.result p{line-height:1.48;font-size:27px}
.result{margin-top:51px;grid-template-columns:714px 1fr;gap:65px}
.matrix{border-collapse:separate;border-spacing:5px;border:0;text-align:center;table-layout:fixed;margin-left:-5px;width:calc(100% + 10px)}
.matrix th{font-size:23px;border:none;padding:9px 3px}
.matrix th:first-child{width:96px;text-align:left}
.matrix td{background:var(--ink);color:white;font-size:34px;height:70px;font-weight:720}
.matrix td:empty{background:#eff0f1}
.result .case{font-size:23px;font-weight:630}
.result h2{font-size:58px;line-height:1.24;letter-spacing:-.04em;color:var(--accent);font-weight:790;margin:9px 0 22px}
.result h2 span{font-size:48px;margin-right:6px}
.verdicts{display:flex;justify-content:space-between;align-items:center;margin-top:44px;padding:19px 25px 0;border-top:1px solid var(--line);font-size:25px;font-weight:535}
.verdicts b{font-weight:800}
.auditview{display:flex;gap:95px;align-items:center;margin:40px 0 0}
.waffle{display:grid;grid-template-columns:repeat(8,52px);gap:9px;margin-left:20px}
.waffle i{height:34px;background:#e4e5e6}
.waffle .miss{background:var(--accent)}
.auditview strong{font-size:144px;line-height:1;font-weight:780;letter-spacing:-.055em}
.auditview small{font-size:55px;margin-left:8px}
.auditview p{margin-top:18px;font-size:30px;font-weight:610;max-width:380px}
.below{border-top:1.5px solid var(--line);padding-top:24px;font-size:27px;letter-spacing:-.026em;position:absolute;left:66px;right:66px;bottom:58px;display:flex;justify-content:space-between;gap:30px}
.audit .below b{white-space:nowrap}
.uses{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:55px -12px 0;text-align:center}
.uses .art{height:177px;margin:0 auto 25px;background-size:auto 100%}
.art.box{width:158px;background-position:left}
.art.hospital{width:188px;background-position:46.2% center}
.art.gov{width:181px;background-position:right}
.uses h2{font-size:31px;font-weight:745;letter-spacing:-.045em;margin-bottom:10px}
.uses>div:first-child h2{color:var(--accent)}
.uses p{font-size:23px;line-height:1.45}
.audience .below{display:block;text-align:center;font-size:27px}
.uses p{margin-bottom:6px}
.timeline{margin-top:105px;display:grid;grid-template-columns:repeat(3,1fr);text-align:center}
.timeline h2{font-size:38px;padding-bottom:41px;position:relative;border-bottom:2px solid #909499;letter-spacing:-.045em}
html[lang=en] .timeline h2{font-size:34px;letter-spacing:-.025em}
.timeline h2:after{content:"";position:absolute;bottom:-13px;left:calc(50% - 12px);background:currentColor;width:24px;height:24px;border-radius:50%;box-shadow:0 0 0 7px white}
.timeline p{margin-top:42px;font-size:27px;padding:0 14px}
.timeline>div:first-child h2{color:var(--accent)}
.timeline>div:first-child h2:after{width:34px;height:34px;bottom:-18px;left:calc(50% - 17px)}
.sequence .people{width:1148px;justify-content:center;border-top:1px solid var(--line);padding-top:22px;gap:70px;bottom:44px}
.ask h1{font-size:75px;font-weight:815;letter-spacing:-.045em;margin:90px 0 44px;line-height:1.13}
html[lang=en] .ask h1{font-size:70px;letter-spacing:-.03em}
.ask p{font-size:29px;line-height:1.5;margin-top:27px;max-width:660px}
.ask .try{font-size:34px;font-weight:790;color:var(--accent);line-height:1.35}
.hand{width:529px;height:661px;right:0;top:38px;z-index:0}
.ask header,.ask p,.ask h1{position:relative;z-index:1}
.backup h1{font-size:44px;margin-top:34px}
html[lang=en] .backup h1{font-size:42px}
.backup header strong{font-weight:720}
.flow4,.flow3{display:grid;grid-template-columns:repeat(4,1fr);gap:28px;margin-top:48px}
.flow3{grid-template-columns:1fr 1fr 1.4fr}
.flow4>div,.flow3>div{border-top:2px solid var(--ink);padding-top:16px}
.flow4 p,.flow3 p{font-size:25px;font-weight:760;margin-bottom:10px}
.flow4 span,.flow3 span{display:block;font-size:23px;line-height:1.45}
.flow4 .gapc,.flow3 .paid{border-top:3px solid var(--accent);color:var(--accent)}
table.kv{margin-top:38px}
.kv th{width:30%;font-size:24px;vertical-align:top;padding:14px 18px}
.kv td{font-size:23px;padding:14px 18px}
table.num{margin-top:40px}
.num th,.num td{padding:14px 18px;font-size:28px}
.num thead th{font-size:22px}
.num tr>*:not(:first-child){text-align:right}
.num em{font-weight:760}
.run{background:#f3f3f3;font-weight:660}
.run th{color:var(--accent)}
table.form{margin-top:34px}
.form th,.form td{font-size:20px;padding:11px 8px}
.refs{margin-top:36px}
.refs tbody th{font-size:23px;width:26%;vertical-align:top}
.refs td{font-size:22px;letter-spacing:-.02em;vertical-align:top}
.refs td:last-child{width:24%;font-size:21px;font-weight:650}
.refs small{display:block;color:var(--muted);font-size:20px;font-weight:470;margin-top:4px}
.lim{font-size:21px;color:var(--muted);border-top:1px solid var(--line);padding-top:12px;margin-top:28px;font-weight:480}
.note{font-size:21px;color:var(--muted);margin-top:26px;font-weight:480;line-height:1.45}
.tag{font-size:20px;color:var(--muted);margin-top:14px}
.calc{font-size:21px;margin-top:12px;font-weight:600}
.hdrlab{font-size:21px;color:var(--muted);margin-top:30px}
.hdr{font:22px/1.4 var(--mono);background:#f3f3f3;padding:12px 16px;margin-top:8px;letter-spacing:0}
.hdr b{color:var(--accent)}
.extra{font-size:23px;margin-top:20px}
ul.list{margin:36px 0 0;padding-left:30px;font-size:25px;line-height:1.45}
ul.list li{margin-bottom:12px}
blockquote{font-size:25px;display:flex;align-items:baseline;gap:16px;margin:34px 0 8px;flex-wrap:wrap}
cite{font-size:20px;color:var(--muted);font-style:normal}
.concl{font-size:26px;font-weight:620;margin-top:26px}
#notes{display:none;position:fixed;inset:auto 0 0;height:40vh;overflow:auto;background:white;padding:15px 4vw 30px;font-size:clamp(16px,1.4vw,23px);line-height:1.6;letter-spacing:-.02em;border-top:3px solid var(--ink)}
#notes.on{display:block}
#nbar{font-size:.85em;font-variant-numeric:tabular-nums;margin-bottom:8px;color:var(--muted)}#nbar b{color:var(--ink)}
#nhead{font-size:1.12em;font-weight:760}
#nko{font-size:.9em;color:var(--muted);margin:3px 0 9px}
#ntext p{margin:0 0 8px}
.over,#ntext sup{color:var(--accent)!important;font-weight:700}
#ntext .cut{color:#81858b;text-decoration:line-through}
#ntext .add{background:#fff0e8}
body.full #ntext .cut{color:inherit;text-decoration:none}
body.full #ntext .add{display:none}
#laps{display:none;position:fixed;top:16px;right:16px;background:var(--ink);color:white;padding:20px 24px;white-space:pre;font:17px/1.6 var(--mono);max-height:90vh;overflow:auto;z-index:6}
#help{position:fixed;bottom:12px;left:50%;transform:translateX(-50%);background:#17191bef;color:#fff;padding:10px 20px;font-size:15px;letter-spacing:0;max-width:95vw;width:max-content;text-align:center;pointer-events:none;opacity:0;transition:opacity .18s;z-index:7}
#help.on{opacity:1}
@media print{
@page{size:1280px 720px;margin:0}
html,body{height:auto;overflow:visible;background:white}
#stage,#deck{position:static;display:block;overflow:visible;transform:none;width:1280px;height:auto}
.slide{position:relative;display:block;width:1280px;height:720px;break-after:page}
.slide:last-child{break-after:auto}
#notes,#notes.on,#laps,#help{display:none!important}
}
"""

JS = r"""
const S=[...document.querySelectorAll('.slide')],N=NOTES,deck=document.getElementById('deck'),$=id=>document.getElementById(id);
let i=Math.max(0,Math.min(S.length-1,(parseInt(location.hash.slice(1))||1)-1));
let run=false,t0=0,acc=0,slideStart=0,slideAcc=0,laps=[],numBuf='',numT=null,helpT=null;
const fmt=s=>{s=Math.max(0,Math.round(s));return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const now=()=>performance.now()/1000;
function total(){return acc+(run?now()-t0:0)}
function slideT(){return slideAcc+(run?now()-slideStart:0)}
function fit(){const h=innerHeight*($('notes').classList.contains('on')?.6:1);$('stage').style.height=h+'px';deck.style.setProperty('--k',Math.min(innerWidth/1280,h/720))}
function lap(){if(run||slideAcc>0){laps.push([i,slideT()]);}}
function go(j){if(j<0||j>=S.length||j===i)return;lap();S[i].classList.remove('cur');i=j;S[i].classList.add('cur');
 slideAcc=0;slideStart=now();location.hash=i+1;draw();$('help').classList.remove('on')}
function draw(){const n=N[i];$('nhead').textContent=n.head;$('nko').textContent=n.ko;$('ntext').innerHTML=n.html;$('notes').scrollTop=0;tick()}
function tick(){const n=N[i],st=slideT(),tt=total();
 $('nbar').innerHTML=`장 <b>${i+1}/${S.length}</b> · ${TL}목표 <b>${n.target||'-'}초</b>(영어 짧은 판 ${n.short}단어 ÷ 분당 110) · 이 장 <b class="${n.target&&st>n.target?'over':''}">${fmt(st)}</b> · 전체 <b class="${tt>420?'over':''}">${fmt(tt)}</b> / 07:00 · ${run?'▶ 재는 중':'⏸ 멈춤(T)'} · ${document.body.classList.contains('full')?'전체판':'짧은 판'}(S)`}
function showLaps(){const el=$('laps');if(el.style.display==='block'){el.style.display='none';return}
 const rows=[...laps,[i,slideT()]].filter(r=>r[1]>0).map(([k,s])=>`${String(k+1).padStart(2)} ${fmt(s)}  목표 ${N[k].target?fmt(N[k].target):'  -  '}`);
 el.textContent='장  걸림  목표\n'+rows.join('\n')+`\n합 ${fmt(total())} / 07:00`;el.style.display='block'}
function help(ms){clearTimeout(helpT);$('help').classList.add('on');if(ms)helpT=setTimeout(()=>$('help').classList.remove('on'),ms)}
addEventListener('keydown',e=>{if(e.altKey||e.metaKey||e.ctrlKey)return;const k=e.key;
 if(/^[0-9]$/.test(k)){numBuf+=k;clearTimeout(numT);numT=setTimeout(()=>{numBuf=''},2000);return}
 if(k==='Enter'&&numBuf){go(Math.min(S.length,parseInt(numBuf))-1);numBuf='';e.preventDefault();return}
 if(['ArrowRight','PageDown',' ','Enter'].includes(k)){go(i+1);e.preventDefault()}
 else if(['ArrowLeft','PageUp','Backspace'].includes(k)){go(i-1);e.preventDefault()}
 else if(k==='Home')go(0);else if(k==='End')go(8);
 else if(k==='n'||k==='N'){$('notes').classList.toggle('on');fit()}
 else if(k==='s'||k==='S'){document.body.classList.toggle('full');tick()}
 else if(k==='t'||k==='T'){if(run){acc+=now()-t0;slideAcc+=now()-slideStart;run=false}else{t0=now();slideStart=now();run=true}tick()}
 else if(k==='r'||k==='R'){run=false;acc=0;slideAcc=0;laps=[];tick()}
 else if(k==='l'||k==='L')showLaps();
 else if(k==='?'){$('help').classList.contains('on')?$('help').classList.remove('on'):help()}
 else if(k==='Escape'){$('help').classList.remove('on');$('laps').style.display='none'}
 else if(k==='f'||k==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}});
$('stage').addEventListener('click',e=>{if(!getSelection().isCollapsed)return;go(e.clientX>innerWidth/2?i+1:i-1)});
if(location.search.includes('notes'))$('notes').classList.add('on');
addEventListener('resize',fit);S[i].classList.add('cur');fit();draw();setInterval(tick,250);
if(!location.hash&&!location.search)help(3800);
"""

HELP = "→/Space 다음 · ← 이전 · 숫자+Enter 그 장으로 · N 노트 · S 짧은 판/전체판 · T 타이머 · R 처음 · L 장별 기록 · F 전체 화면 · ? 도움말"
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
BODY = (f"""<main id="stage"><div id="deck">{''.join(SLIDES)}</div></main>
<aside id="notes"><div id="nbar"></div><div id="nhead"></div><div id="nko"></div><div id="ntext"></div></aside>
<aside id="laps"></aside><div id="help">{HELP}</div>
<script>const NOTES={json.dumps(notes, ensure_ascii=False)};const TL={json.dumps(T['tl'], ensure_ascii=False)};{JS}</script>""")


def font_b64(text):
    """덱에 쓰인 글자만 남긴 Pretendard(OFL) — 라이선스 이름표(name 표)는 그대로 둔다."""
    from fontTools.ttLib import TTFont
    from fontTools import subset
    f = TTFont(ASSET / "PretendardVariable.woff2")
    o = subset.Options()
    o.flavor, o.layout_features, o.name_IDs, o.name_languages, o.notdef_outline = "woff2", ["*"], ["*"], ["*"], True
    sub = subset.Subsetter(o)
    sub.populate(text=text + "".join(chr(c) for c in range(32, 127)))
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def img_b64(name):
    return base64.b64encode((ASSET / name).read_bytes()).decode()


FONT = font_b64(html.unescape(re.sub(r"<[^>]+>", " ", BODY)) + json.dumps(notes, ensure_ascii=False))
OFL = (ASSET / "OFL.txt").read_text(encoding="utf-8").replace("--", "—")
ASSET_CSS = ("@font-face{font-family:Deck;src:url('data:font/woff2;base64," + FONT + "') format('woff2');font-weight:100 900;font-display:swap}"
             ".hero{background-image:url('data:image/webp;base64," + img_b64("hero.webp") + "')}"
             ".uses .art{background-image:url('data:image/webp;base64," + img_b64("uses.webp") + "')}"
             ".hand{background-image:url('data:image/webp;base64," + img_b64("hand.webp") + "')}")
page = f"""<!DOCTYPE html>
<html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{T['page_title']}</title>
<!-- 초안 · 만든 때 {stamp} · 화면 디자인 = 박세준 개선버전(커밋 61e69a8) · 내용 = 덱 v4 + 12/19 결정(4장 도구 줄 · 7장 사업 줄) + 독립 검토 반영(v7) + 언어 · 마이크로바이옴 검토 반영(v8) + 포스터 · 대본 검토 반영(v9) · 노트 = {(SCRIPT_KO if LANG == 'ko' else SCRIPT_EN).name} · 다시 만들기 = 덱만들기_해외발표.py{' --ko' if LANG == 'ko' else ''}{' --lite' if LITE else ''}{' --pitch' if PITCH else ''} -->
<!-- 삽화 세 장: AI 이미지 생성 그림(박세준 개선버전에서 가져와 크기만 줄임 · 덱_자료/README.md) · Illustrative only -->
<!-- 글꼴: Pretendard(이 덱에 쓰인 글자만 남김) · {OFL} -->
<style>{CSS}</style>
<style>{ASSET_CSS}</style></head>
<body>{BODY}</body></html>"""
OUT.write_text(page, encoding="utf-8")
print(OUT.name, LANG, len(page), "bytes ·", "영어 짧은 판 합", sum(n["short"] for n in notes), "단어 · 목표 합", sum(n["target"] for n in notes), "초")
