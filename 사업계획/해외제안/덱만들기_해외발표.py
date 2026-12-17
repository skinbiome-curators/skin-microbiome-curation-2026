# -*- coding: utf-8 -*-
"""해외 발표 덱(HTML 한 파일) 만들기 — 화면 = 화면구성 v3 · 발표자 노트 = 대본 v2.

    python -I 덱만들기_해외발표.py [출력파일이름]            # 영어 덱(발표용)
    python -I 덱만들기_해외발표.py [출력파일이름] --ko       # 한국어 덱(팀원 이해용 · 노트 = 한국어 번역)

대본 v2(해외발표_7분_대본_v2_261217.md) · 한국어 번역(해외발표_7분_대본_v2_한국어_261218.md)을 고치면 다시 돌려 노트를 맞춘다.
화면 글은 이 파일의 TXT(언어별)에 있다 — 두 언어의 장 · 그림 · 강조 자리는 같다. 한국어 덱의 목표 초는 영어 발표 기준.
덱 조작: (주소 끝에 ?notes 를 붙이면 노트가 열린 채 시작) → / Space 다음 · ← 이전 · N 노트 · S 짧은 판/전체판 · T 연습 타이머 시작/멈춤 · R 타이머 처음부터 · L 장별 기록 · F 전체 화면.
"""
import html, json, re, sys, datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
LANG = "ko" if "--ko" in sys.argv else "en"
SCRIPT_EN = HERE / "해외발표_7분_대본_v2_261217.md"
SCRIPT_KO = HERE / "해외발표_7분_대본_v2_한국어_261218.md"
OUT = HERE / (ARGS[0] if ARGS else ("해외발표_덱_v1_한국어.html" if LANG == "ko" else "해외발표_덱_v1.html"))

ACCENT, INK, SUB, LINE = "#C2410C", "#111827", "#374151", "#6B7280"
WPM = 110  # 목표 초 = 영어 짧은 판 단어 ÷ 분당 110(천천히 · 보수적으로)

# ---------- 대본 읽기 ----------
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.\-%]*")


def sections(path):
    md = path.read_text(encoding="utf-8")
    body = md[md.index("\n## 1 · "):]
    body = body.split("\n---\n\n## 단어 수", 1)[0]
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

# ---------- 화면 글(언어별 · 자리는 같음) ----------
TXT = {
    "en": dict(
        strip=["Problem", "Gap", "Proposal", "Ask"], backup="Backup", badge="",
        c_title="Record and check run allocation before sequencing",
        c_lines=["Run allocation: which samples go on which sequencing run", "A small addition to microbiome quality control."],
        c_ask="Ask: could it be tested in a collaborative study?",
        c_team="[Team name] · [Name — role] · [Name — role] · [Name — role] · [University], Korea",
        s2_title="Before and after were sequenced on different runs", s2_before="Before (week 0)", s2_after="After (4 weeks)",
        s2_cap='Time point (= run) explains <b class="num2">45.7%</b> of the differences between samples',
        s2_tag="PERMANOVA R² · Bray–Curtis &nbsp;&nbsp; ENA PRJEB44885",
        s3_title="A fully confounded design cannot be corrected afterwards", s3_bal="Balanced", s3_con="Confounded",
        s3_runs=["Run A", "Run B"], s3_before="before", s3_after="after",
        s4_title="QC covers accuracy well, but not run allocation",
        s4=[("Reference reagents", "NIBSC", "✓ accuracy"), ("Interlaboratory comparisons", "MHRA-led", "✓ accuracy"),
            ("Reporting guidelines", "STORMS · STREAMS", "report only"), ("Run allocation before sequencing", "", "no programme found")],
        s5_title="Korea's national guideline also has no run rule",
        s5=["Reference mocks, incl. skin", "Five QC rounds", "Virtual test data", "Controls in every experiment"],
        s5_gap=("Run allocation:", "no rule, no field"),
        s6_title="Our proposal has three small parts",
        s6=["Run record form", "Skin virtual dataset with known answers and traps", "Allocation table, filled in before sequencing"],
        s7_title="The table gives a verdict before a single read", weeks=["Week 0", "Week 2", "Week 4"],
        chips=["✓ One run", "✓ Balanced", "△ Partly confounded", "✗ Confounded", "? Cannot check"], s7_cap="▲ the skincare trial",
        s8_title="23 of 48 public skin studies could not be checked", s8_leg="no run information left (23)",
        s8_line="Product trials we could check: 2 of 4 confounded",
        s9_title="Could this be tested in a collaborative study?",
        s9_concl="Run allocation should be recorded and checked before sequencing, as part of quality control.",
        s9_share="We are happy to share the form and our results.", s9_contact="[contact]",
        b1_title="What the study reported", b1_rep="Reported (Hwang et al. 2021)",
        b1_q="“the skincare product appears to regulate the skin microbiome composition”",
        b1_runs="Runs (ENA PRJEB44885)", b1_rl=["Week 0 → run 242", "Week 2 → runs 241, 244", "Week 4 → run 243"],
        b1_concl="We cannot tell product from run. We do not say the result is wrong.",
        b2_title="45.7% depends on the measure; week 0 stands apart in all", b2_h=["Time point (= run)", "Person"],
        b2_r=["Bray–Curtis", "CLR", "Bray–Curtis, six week-0-only genera removed"],
        b2_tag="PERMANOVA R² · permutations within subject (9,999)",
        page_title="Record and check run allocation before sequencing — draft", tl="",
    ),
    "ko": dict(
        strip=["문제", "빈칸", "제안", "요청"], backup="예비", badge="한국어 이해용 · 발표는 영어 덱으로",
        c_title="시퀀싱 전에 런 배정을 기록하고 점검하자",
        c_lines=["런 배정(run allocation): 어떤 시료가 어떤 시퀀싱 런에 들어가는가", "마이크로바이옴 정도관리에 더하는 작은 부품"],
        c_ask="요청: 공동 연구에서 시험해 볼 수 있을까?",
        c_team="[팀 이름] · [이름 — 역할] · [이름 — 역할] · [이름 — 역할] · [학교], 한국",
        s2_title="사용 전과 후가 서로 다른 런에서 시퀀싱됐다", s2_before="사용 전 (0주)", s2_after="사용 후 (4주)",
        s2_cap='시점(= 런)이 시료 사이 차이의 <b class="num2">45.7%</b>를 설명',
        s2_tag="PERMANOVA R² · Bray–Curtis &nbsp;&nbsp; ENA PRJEB44885",
        s3_title="완전히 교란된 설계는 나중에 보정할 수 없다", s3_bal="균형 (Balanced)", s3_con="교란 (Confounded)",
        s3_runs=["런 A", "런 B"], s3_before="사용 전", s3_after="사용 후",
        s4_title="정도관리는 정확도는 잘 보지만, 런 배정은 보지 않는다",
        s4=[("표준물질", "NIBSC", "✓ 정확도"), ("실험실 간 비교", "MHRA 주도", "✓ 정확도"),
            ("보고 지침", "STORMS · STREAMS", "보고만 요구"), ("시퀀싱 전 런 배정", "", "하는 프로그램 못 찾음")],
        s5_title="한국 국가 지침에도 런 규칙은 없다",
        s5=["표준물질 (피부&nbsp;포함)", "정도관리 5회", "가상 데이터", "모든 실험에 대조"],
        s5_gap=("런 배정:", "규칙&nbsp;없음, 칸&nbsp;없음"),
        s6_title="우리 제안은 작은 부품 세 가지",
        s6=["런 기록 양식", "정답 · 함정이 있는 피부 가상 데이터", "시퀀싱 전에 채우는 배정표"],
        s7_title="배정표는 읽기 전에 판정을 낸다", weeks=["0주", "2주", "4주"],
        chips=["✓ 한 런", "✓ 균형", "△ 부분 교란", "✗ 완전 교란", "? 확인 불가"], s7_cap="▲ 그 스킨케어 시험",
        s8_title="공개 피부 연구 48건 중 23건은 점검조차 못 했다", s8_leg="런 정보가 지워짐 (23)",
        s8_line="점검할 수 있었던 제품 시험: 4건 중 2건 교란",
        s9_title="공동 연구에서 시험해 볼 수 있을까?",
        s9_concl="런 배정은 시퀀싱 전에, 정도관리의 일부로 기록하고 점검해야 한다.",
        s9_share="양식과 결과를 기꺼이 공유하겠다.", s9_contact="[연락처]",
        b1_title="원 논문이 보고한 것", b1_rep="보고 (Hwang 외 2021)",
        b1_q="“스킨케어 제품이 피부 마이크로바이옴 구성을 조절하는 것으로 보인다” (원문 번역)",
        b1_runs="런 (ENA PRJEB44885)", b1_rl=["0주 → run 242", "2주 → run 241, 244", "4주 → run 243"],
        b1_concl="제품과 런을 가를 수 없다. 결과가 틀렸다고 말하지는 않는다.",
        b2_title="45.7%는 척도에 따라 달라진다 — 어느 쪽이든 0주는 따로 떨어진다", b2_h=["시점(= 런)", "사람"],
        b2_r=["Bray–Curtis", "CLR", "Bray–Curtis, 0주 전용 6속 뺌"],
        b2_tag="PERMANOVA R² · 사람 안에서 섞기 9,999번",
        page_title="시퀀싱 전에 런 배정을 기록하고 점검하자 — 한국어 이해용 초안", tl="영어 발표 기준 ",
    ),
}
T = TXT[LANG]


def strip(k):
    cur = T["strip"][k]
    return '<div class="strip">' + " · ".join(
        f'<span class="{"on" if x == cur else ""}">{x}</span>' for x in T["strip"]) + "</div>"


def dots(x0, y, pattern, r=7, step=18):
    out = []
    for i, f in enumerate(pattern):
        cx = x0 + i * step
        out.append(f'<circle cx="{cx}" cy="{y}" r="{r}" fill="{INK if f else "#fff"}" stroke="{INK}" stroke-width="2"/>')
    return "".join(out)


def arrow(x1, x2, y):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2 - 12}" y2="{y}" stroke="{LINE}" stroke-width="3"/>'
            f'<path d="M{x2 - 14},{y - 9} L{x2},{y} L{x2 - 14},{y + 9} Z" fill="{LINE}"/>')


S2_SVG = f'''<svg viewBox="0 0 1152 300" class="fig" role="img" aria-label="{T['s2_before']}: run 242 (25). {T['s2_after']}: run 243 (25).">
<text x="0" y="88" class="lab">{T['s2_before']}</text>{dots(250, 80, [1] * 25)}{arrow(700, 820, 80)}
<rect x="840" y="45" width="200" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="940" y="91" class="box" text-anchor="middle">run 242</text>
<text x="940" y="172" text-anchor="middle" class="neq">≠</text>
<text x="0" y="238" class="lab">{T['s2_after']}</text>{dots(250, 230, [0] * 25)}{arrow(700, 820, 230)}
<rect x="840" y="195" width="200" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="940" y="241" class="box" text-anchor="middle">run 243</text>
</svg>'''


def panel(x, title, ok, rows, accent):
    col = ACCENT if accent else INK
    sw = 3 if accent else 1.5
    out = [f'<rect x="{x}" y="0" width="540" height="300" rx="14" fill="#fff" stroke="{col if accent else LINE}" stroke-width="{sw}"/>',
           f'<text x="{x + 36}" y="56" class="ph" fill="{col}">{title}  {ok}</text>']
    for k, (name, pat) in enumerate(rows):
        y = 140 + k * 90
        out.append(f'<text x="{x + 36}" y="{y + 9}" class="lab2">{name}</text>')
        out.append(dots(x + 190, y, pat, r=15, step=54))
    return "".join(out)


RA, RB = T["s3_runs"]
S3_SVG = (f'<svg viewBox="0 0 1152 360" class="fig" role="img" aria-label="{T["s3_bal"]} / {T["s3_con"]}">'
          + panel(0, T["s3_bal"], "✓", [(RA, [1, 0, 1, 0, 1, 0]), (RB, [0, 1, 0, 1, 0, 1])], False)
          + panel(612, T["s3_con"], "✗", [(RA, [1] * 6), (RB, [0] * 6)], True)
          + f'<circle cx="12" cy="340" r="9" fill="{INK}"/><text x="30" y="347" class="tag">{T["s3_before"]}</text>'
            f'<circle cx="132" cy="340" r="9" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="150" y="347" class="tag">{T["s3_after"]}</text>'
            f'<text x="1152" y="347" class="tag" text-anchor="end">Gibbons 2018 · Foxx 2025</text></svg>')


def tiles(items, w, h, fs):
    out = ['<div class="tiles">']
    for it in items:
        cls = "tile dash" if it.get("gap") else "tile"
        out.append(f'<div class="{cls}" style="width:{w}px;height:{h}px;font-size:{fs}px">'
                   f'<div class="tt">{it["t"]}</div><div class="ts">{it.get("s", "")}</div>'
                   f'<div class="tr">{it.get("r", "")}</div></div>')
    return "".join(out) + "</div>"


S4 = tiles([{"t": t, "s": s, "r": r} for t, s, r in T["s4"][:3]]
           + [{"t": T["s4"][3][0], "s": "", "r": T["s4"][3][2], "gap": True}], 250, 300, 26)
S5 = tiles([{"t": t, "r": "✓"} for t in T["s5"]] + [{"t": T["s5_gap"][0], "s": T["s5_gap"][1], "r": "", "gap": True}], 200, 260, 24)


def parts():
    out = ['<div class="tiles">']
    for k, (num, t) in enumerate(zip(["①", "②", "③"], T["s6"])):
        out.append(f'<div class="tile{" key" if k == 2 else ""}" style="width:340px;height:300px;font-size:30px">'
                   f'<div class="num">{num}</div><div class="tt">{t}</div></div>')
    return "".join(out) + "</div>"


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
         f'<div class="chipcol"><div class="chip hot">{c[3]}</div><div class="cap">{T["s7_cap"]}</div></div>'
         f'<div class="chip">{c[4]}</div></div>')


def waffle():
    out = [f'<svg viewBox="0 0 860 160" class="waffle" role="img" aria-label="48 · {T["s8_leg"]}">']
    for k in range(48):
        r, cc = divmod(k, 16)
        x, y = cc * 54, r * 54
        if k < 23:
            out.append(f'<rect x="{x}" y="{y}" width="44" height="44" rx="4" fill="{ACCENT}"></rect>')
        else:
            out.append(f'<rect x="{x + 1}" y="{y + 1}" width="42" height="42" rx="4" fill="#fff" stroke="{LINE}" stroke-width="2"></rect>')
    return "".join(out) + "</svg>"


BADGE = f'<p class="badge">{T["badge"]}</p>' if T["badge"] else ""
SLIDES = [
    f'''<section class="slide cover">{BADGE}
<h1 class="hot">{T['c_title']}</h1>
<p class="l1">{T['c_lines'][0]}</p>
<p class="l1">{T['c_lines'][1]}</p>
<p class="l1 b">{T['c_ask']}</p>
<p class="team">{T['c_team']}</p></section>''',
    f'''<section class="slide">{strip(0)}
<h1>{T['s2_title']}</h1>{S2_SVG}
<p class="cap2">{T['s2_cap']}</p>
<p class="tagline">{T['s2_tag']}</p></section>''',
    f'''<section class="slide">{strip(0)}
<h1>{T['s3_title']}</h1>{S3_SVG}</section>''',
    f'''<section class="slide">{strip(1)}
<h1>{T['s4_title']}</h1>{S4}</section>''',
    f'''<section class="slide">{strip(1)}
<h1>{T['s5_title']}</h1>{S5}</section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s6_title']}</h1>{parts()}</section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s7_title']}</h1>
<div class="s7">{grid()}<div class="down">▼</div>{CHIPS}</div></section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s8_title']}</h1>
<div class="s8">{waffle()}
<p class="legend"><span class="sw"></span>{T['s8_leg']}</p>
<p class="l2">{T['s8_line']}</p></div></section>''',
    f'''<section class="slide">{strip(3)}
<h1 class="hot">{T['s9_title']}</h1>
<p class="concl">{T['s9_concl']}</p>
<p class="l1">{T['s9_share']}</p>
<p class="team">{T['s9_contact']}</p></section>''',
    f'''<section class="slide backup"><div class="strip"><span class="on">{T['backup']}</span></div>
<h1>{T['b1_title']}</h1>
<div class="two"><div><h2>{T['b1_rep']}</h2>
<p><i>Cutibacterium</i> 10.01% → 19.61% → 26.41%</p><p><i>Staphylococcus</i> 6.08% → 19.59% → 14.62%</p>
<p class="q">{T['b1_q']}</p></div>
<div><h2>{T['b1_runs']}</h2>{''.join(f'<p>{x}</p>' for x in T['b1_rl'])}</div></div>
<p class="concl">{T['b1_concl']}</p></section>''',
    f'''<section class="slide backup"><div class="strip"><span class="on">{T['backup']}</span></div>
<h1>{T['b2_title']}</h1>
<table class="tb"><tr><th></th><th>{T['b2_h'][0]}</th><th>{T['b2_h'][1]}</th></tr>
<tr><td>{T['b2_r'][0]}</td><td>45.7%</td><td>39.8%</td></tr>
<tr><td>{T['b2_r'][1]}</td><td>25.7%</td><td>35.2%</td></tr>
<tr><td>{T['b2_r'][2]}</td><td>12.8%</td><td>64.1%</td></tr></table>
<p class="tagline">{T['b2_tag']}</p></section>''',
]

KO = [
    "볼 것: 제목. ‘run allocation’을 여기서 한 번 풀이하고, 요구를 미리 말한다.",
    "볼 것: run 242 ≠ run 243. 0주 25개 모두 242 · 4주 25개 모두 243(12/17 다시 받기로 75개 모두 확인). 45.7 % 는 Bray–Curtis — CLR 은 25.7 %(예비 B2).",
    "볼 것: Confounded 칸. 완전히 겹치면 갈라 낼 정보가 없다. de Goffau 사례는 말로만 — ‘보정 실패’가 아니라 ‘알아채지 못한 배치’.",
    "볼 것: 점선 칸. 앞 세 칸은 듣는 사람의 일 — 강점으로 먼저 인정. INSTAND 는 말하지 않는다(채점 항목 못 찾음).",
    "볼 것: 점선 칸. 4장과 같은 꼴 — 같은 빈칸이 한국 지침에도. ‘QC framework’라고 하지 않는다(「정도관리 부재」).",
    "볼 것: ③ 배정표. 마지막에 ‘most important’ → 다음 장으로 바로.",
    "볼 것: ✗ Confounded = 2장의 시험. 좋고 나쁨은 기호로.",
    "볼 것: 23칸. ‘흔하다’고 하지 않는다 — 지금은 확인조차 못 한다는 것.",
    "볼 것: 제목 = 요구. 비유는 말로만.",
    "예비 — 질문이 나올 때만 · 팀 결정 전(특정 회사 시험의 결론을 짚는 장). ‘틀렸다’가 아니라 ‘제품과 런을 가를 수 없다’까지만. 원문: PMC8494714(12/17 재대조 ✅).",
    "예비 — ‘45.7 % 는 어떤 지표?’ 질문용. 어느 판이든 0주는 따로 떨어진다(E93 · E94).",
]

notes += [{"head": "B1 · " + T["b1_title"], "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0},
          {"head": "B2 · " + T["b2_title"], "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0}]
for n, k in zip(notes, KO):
    n["ko"] = k

CSS = """
*{box-sizing:border-box}html,body{margin:0;height:100%;word-break:keep-all;background:#E5E7EB;font-family:"Segoe UI","Helvetica Neue",Arial,"Malgun Gothic",sans-serif;color:INK}
#stage{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}
#deck{width:1280px;height:720px;position:relative;transform-origin:center center}
.slide{position:absolute;inset:0;background:#fff;padding:56px 64px;display:none;flex-direction:column;box-shadow:0 2px 12px rgba(0,0,0,.15)}
.slide.cur{display:flex}
.strip{font-size:17px;color:LINE;letter-spacing:.02em;margin-bottom:14px}.strip .on{color:INK;font-weight:700}
h1{font-size:44px;line-height:1.15;margin:0 0 30px;font-weight:700;letter-spacing:-.01em}
h1.hot,.hot{color:ACCENT}
.cover{justify-content:center}.cover h1{font-size:60px;margin-bottom:40px}
.badge{position:absolute;bottom:40px;right:64px;font-size:18px;color:SUB;border:1.5px solid LINE;border-radius:20px;padding:4px 14px;margin:0}
.l1{font-size:30px;margin:0 0 14px}.b{font-weight:700}.team{font-size:20px;color:SUB;margin-top:auto}
.fig{width:100%;height:auto}.lab{font-size:28px;font-weight:600;fill:INK}.lab2{font-size:26px;fill:INK}.box{font-size:30px;font-weight:700;fill:INK}
.neq{font-size:76px;font-weight:700;fill:ACCENT}.ph{font-size:32px;font-weight:700}.tag{font-size:19px;fill:SUB}
.cap2{font-size:30px;margin:18px 0 6px}.num2{font-size:40px}.tagline{font-size:19px;color:SUB;margin:6px 0 0}
.tiles{display:flex;gap:26px;align-items:stretch;margin-top:10px}
.tile{border:1.5px solid LINE;border-radius:14px;padding:26px 22px;display:flex;flex-direction:column}
.tile .tt{font-weight:700;line-height:1.2}.tile .ts{color:SUB;margin-top:12px;font-size:.85em}.tile .tr{margin-top:auto;font-size:.95em}
.tile.dash{border:3px dashed ACCENT;color:ACCENT}.tile.dash .ts{color:ACCENT}
.tile .num{font-size:44px;line-height:1;margin-bottom:22px;color:LINE}.tile.key{border:4px solid ACCENT}.tile.key .num{color:ACCENT}
.s7{display:flex;flex-direction:column;align-items:center}.grid{width:620px;height:auto}.gh{font-size:20px;fill:SUB}.gh2{font-size:22px;font-weight:600;fill:INK}.gn{font-size:20px;fill:#fff;font-weight:700}
.down{font-size:24px;color:LINE;margin:2px 0 10px}
.chips{display:flex;gap:16px;align-items:flex-start}.chip{border:1.5px solid LINE;border-radius:30px;padding:10px 20px;font-size:24px;white-space:nowrap}
.chipcol{display:flex;flex-direction:column;align-items:center}.chip.hot{border:3px solid ACCENT;color:ACCENT;font-weight:700}.cap{color:ACCENT;font-size:20px;margin-top:8px}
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
let run=false,t0=0,acc=0,slideStart=0,slideAcc=0,laps=[];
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

stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
page = f"""<!DOCTYPE html>
<html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{T['page_title']}</title>
<!-- 초안 · 팀 확인 전 · 만든 때 {stamp} · 화면 = 해외발표_7분_화면구성_v3_261217.md · 노트 = {(SCRIPT_KO if LANG == 'ko' else SCRIPT_EN).name} · 다시 만들기 = 덱만들기_해외발표.py{' --ko' if LANG == 'ko' else ''} -->
<style>{CSS}</style></head>
<body><div id="stage"><div id="deck">{''.join(SLIDES)}</div></div>
<div id="notes"><div id="nbar"></div><div id="nhead" style="font-weight:700"></div><div id="nko"></div><div id="ntext"></div></div>
<div id="laps"></div><div id="help">→/Space 다음 · ← 이전 · N 노트 · S 짧은/전체 · T 타이머 · R 처음 · L 장별 기록 · F 전체 화면</div>
<script>const NOTES={json.dumps(notes, ensure_ascii=False)};const TL={json.dumps(T['tl'], ensure_ascii=False)};{JS}</script></body></html>"""
OUT.write_text(page, encoding="utf-8")
print(OUT.name, LANG, len(page), "bytes ·", "영어 짧은 판 합", sum(n["short"] for n in notes), "단어 · 목표 합", sum(n["target"] for n in notes), "초")
