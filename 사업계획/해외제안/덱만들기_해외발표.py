# -*- coding: utf-8 -*-
"""해외 발표 덱(HTML 한 파일) 만들기 — 싱가포르 사업 피칭 9장(v2 덱 · 대본 v3).

    python -I 덱만들기_해외발표.py [출력파일이름]            # 영어 덱(발표용)
    python -I 덱만들기_해외발표.py [출력파일이름] --ko       # 한국어 덱(팀원 이해용 · 노트 = 한국어 번역)

노트 = 대본 v3(해외발표_7분_대본_v3_261218.md) · 한국어 번역(해외발표_7분_대본_v3_한국어_261218.md). 대본을 고치면 다시 돌린다.
화면 글은 이 파일의 TXT(언어별)에 있다 — 두 언어의 장 · 그림 · 강조 자리는 같다. 한국어 덱의 목표 초는 영어 발표 기준.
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
OUT = HERE / (ARGS[0] if ARGS else ("해외발표_덱_v2_한국어.html" if LANG == "ko" else "해외발표_덱_v2.html"))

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
        c_title="A one-page check before sequencing protects microbiome studies",
        c_lines=["The mistake: groups you compare end up on different sequencing runs",
                 "The fix: a simple check, done before sequencing"],
        c_ask="Ask: could it help your next study?",
        c_team="[Team name] · Soomi Jang — research &amp; business plan · Seungmin Lee — pitch · Sejun Park — Q&amp;A · [University], Korea",
        s2_title="Bigger microbiome studies are sequenced over many runs",
        s2=[("6,000+", "GLOW · IMH, TTSH, NHG Polyclinics"), ("Thousands", "Asian Skin Microbiome Programme"),
            ("15,000+", "Korea national programme, next phase")],
        s2_gap="Many sequencing runs", s2_tag="A*STAR GIS 2025 · A*STAR 2022 · KDCA 2026",
        s3_title="Before and after were sequenced on different runs", s3_before="Before (week 0)", s3_after="After (4 weeks)",
        s3_cap='Time point (= run) explains <b class="num2">45.7%</b> of the differences between samples',
        s3_tag="PERMANOVA R² · Bray–Curtis &nbsp;&nbsp; ENA PRJEB44885",
        s4_title="Today's checks come after sequencing or look at accuracy",
        s4=[("Batch correction", "after sequencing", "✗ if fully confounded"),
            ("External quality assessment", "clinical laboratories", "✓ accuracy"),
            ("Reporting guidelines", "STORMS · STREAMS", "report afterwards"),
            ("Run allocation, before sequencing", "", "no programme found")],
        s5_title="A one-page table gives a verdict before sequencing", weeks=["Week 0", "Week 2", "Week 4"],
        chips=["✓ One run", "✓ Balanced", "△ Partly confounded", "✗ Confounded", "? Cannot check"], s5_cap="▲ the skincare trial",
        s5_plus="+ Run record form &nbsp;&nbsp; + Skin virtual dataset",
        s6_title="23 of 48 public skin studies could not even be checked", s6_leg="no run information left (23)",
        s6_line="Product trials we could check: 2 of 4 confounded",
        s7_title="It helps most where someone else fills the runs",
        s7=[("①", "Organisations using outside sequencing labs", "hundreds to thousands of samples a month (AMILI)"),
            ("②", "Hospital research cohorts", "samples pooled over many runs"),
            ("③", "National quality programmes", "Korea: next phase plans external quality assessment")],
        s7_offer="We offer: a check per study · the record template · the virtual dataset",
        s8_title="Others work after sequencing; our check looks at the design before",
        s8_steps=["Design", "Sequencing", "Analysis"],
        s8_marks=["Our check", "Quality assessment: accuracy", "Batch correction"],
        s8_team="[Team name] · Soomi Jang — research &amp; business plan · Seungmin Lee — pitch · Sejun Park — Q&amp;A",
        s9_title="Could this help your next study?",
        s9_concl="Record and check run allocation before sequencing.",
        s9_q="Who decides run allocation in your studies, and is it recorded?",
        s9_try="Try the form with us on your next study, free of charge.", s9_contact="[contact]",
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
        page_title="A one-page check before sequencing protects microbiome studies — draft", tl="",
    ),
    "ko": dict(
        strip=["문제", "해결", "사업", "요청"], backup="예비", badge="한국어 이해용 · 발표는 영어 덱으로",
        c_title="시퀀싱 전 한 장짜리 점검이 마이크로바이옴 연구를 지킨다",
        c_lines=["실수: 비교할 집단들이 서로 다른 시퀀싱 런에 들어간다",
                 "해결: 시퀀싱 전에 하는 간단한 점검"],
        c_ask="요청: 여러분의 다음 연구에 도움이 될까?",
        c_team="[팀 이름] · 장수미 — 조사와 사업계획 · 이승민 — 발표 · 박세준 — 질의응답 · [학교], 한국",
        s2_title="더 큰 마이크로바이옴 연구는 여러 런에 나뉘어 시퀀싱된다",
        s2=[("6,000명+", "GLOW · IMH · TTSH · NHG 폴리클리닉"), ("수천 명", "아시아 피부 마이크로바이옴 프로그램"),
            ("15,000건+", "한국 국가 사업 다음 단계")],
        s2_gap="여러 시퀀싱 런", s2_tag="A*STAR GIS 2025 · A*STAR 2022 · 질병청 2026",
        s3_title="사용 전과 후가 서로 다른 런에서 시퀀싱됐다", s3_before="사용 전 (0주)", s3_after="사용 후 (4주)",
        s3_cap='시점(= 런)이 시료 사이 차이의 <b class="num2">45.7%</b>를 설명',
        s3_tag="PERMANOVA R² · Bray–Curtis &nbsp;&nbsp; ENA PRJEB44885",
        s4_title="지금의 점검은 시퀀싱 뒤에 하거나 정확도를 본다",
        s4=[("배치 보정", "시퀀싱 뒤", "✗ 완전 교란이면 안 됨"),
            ("외부정도관리", "임상 검사실", "✓ 정확도"),
            ("보고 지침", "STORMS · STREAMS", "끝난 뒤 보고"),
            ("시퀀싱 전 런 배정", "", "하는 프로그램 못 찾음")],
        s5_title="한 장짜리 배정표가 시퀀싱 전에 판정을 낸다", weeks=["0주", "2주", "4주"],
        chips=["✓ 한 런", "✓ 균형", "△ 부분 교란", "✗ 완전 교란", "? 확인 불가"], s5_cap="▲ 그 스킨케어 시험",
        s5_plus="+ 런 기록 양식 &nbsp;&nbsp; + 피부 가상 데이터",
        s6_title="공개 피부 연구 48건 중 23건은 점검조차 못 했다", s6_leg="런 정보가 지워짐 (23)",
        s6_line="점검할 수 있었던 제품 시험: 4건 중 2건 교란",
        s7_title="런을 다른 누군가가 채우는 곳에서 가장 쓸모 있다",
        s7=[("①", "바깥 시퀀싱 업체를 쓰는 조직", "한 달 수백–수천 시료 (AMILI)"),
            ("②", "병원 연구 코호트", "여러 런에 걸쳐 모은 시료"),
            ("③", "국가 정도관리 사업", "한국: 다음 단계에 외부정도관리 계획")],
        s7_offer="드리는 것: 연구별 점검 · 기록 양식 · 가상 데이터",
        s8_title="다른 방법은 시퀀싱 뒤에 일하고, 우리 점검은 그 전에 설계를 본다",
        s8_steps=["설계", "시퀀싱", "분석"],
        s8_marks=["우리 점검", "외부정도관리: 정확도", "배치 보정"],
        s8_team="[팀 이름] · 장수미 — 조사와 사업계획 · 이승민 — 발표 · 박세준 — 질의응답",
        s9_title="여러분의 다음 연구에 도움이 될까?",
        s9_concl="시퀀싱 전에 런 배정을 기록하고 점검하세요.",
        s9_q="여러분의 연구에서는 누가 런 배정을 정하고, 기록되나요?",
        s9_try="다음 연구에서 이 양식을 함께, 무료로 써 보고 싶습니다.", s9_contact="[연락처]",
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
        page_title="시퀀싱 전 한 장짜리 점검이 마이크로바이옴 연구를 지킨다 — 한국어 이해용 초안", tl="영어 발표 기준 ",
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
    out.append(f'<div class="tile dash" style="width:200px;height:230px;justify-content:center;padding:22px 18px"><div class="tt" style="font-size:30px">{T["s2_gap"]}</div></div>')
    return "".join(out) + "</div>"


S3_SVG = f'''<svg viewBox="0 0 1152 300" class="fig" role="img" aria-label="{T['s3_before']}: run 242 (25). {T['s3_after']}: run 243 (25).">
<text x="0" y="88" class="lab">{T['s3_before']}</text>{dots(250, 80, [1] * 25)}{arrow(700, 820, 80)}
<rect x="840" y="45" width="200" height="70" rx="10" fill="#fff" stroke="{INK}" stroke-width="2"/><text x="940" y="91" class="box" text-anchor="middle">run 242</text>
<text x="940" y="172" text-anchor="middle" class="neq">≠</text>
<text x="0" y="238" class="lab">{T['s3_after']}</text>{dots(250, 230, [0] * 25)}{arrow(700, 820, 230)}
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
        out.append(f'<div class="tile{" key" if k == 0 else ""}" style="width:340px;height:300px;font-size:26px">'
                   f'<div class="num">{num}</div><div class="tt">{t}</div><div class="ts">{s}</div></div>')
    return "".join(out) + "</div>"


def s8_fig():
    st, mk = T["s8_steps"], T["s8_marks"]
    xs = [190, 576, 962]
    out = ['<svg viewBox="0 0 1152 250" class="fig" role="img" aria-label="' + " → ".join(st) + '">',
           f'<line x1="60" y1="70" x2="1080" y2="70" stroke="{LINE}" stroke-width="3"/>',
           f'<path d="M1078,58 L1100,70 L1078,82 Z" fill="{LINE}"/>']
    for k, (x, s, m) in enumerate(zip(xs, st, mk)):
        hot = k == 0
        col = ACCENT if hot else INK
        out.append(f'<circle cx="{x}" cy="70" r="{16 if hot else 11}" fill="{col}"/>')
        out.append(f'<text x="{x}" y="34" class="lab" text-anchor="middle">{s}</text>')
        out.append(f'<rect x="{x - 175}" y="120" width="350" height="76" rx="12" fill="#fff" stroke="{col}" stroke-width="{3 if hot else 1.5}"/>')
        out.append(f'<text x="{x}" y="167" class="{"mk hotmk" if hot else "mk"}" text-anchor="middle">{m}</text>')
        out.append(f'<line x1="{x}" y1="86" x2="{x}" y2="120" stroke="{col}" stroke-width="2"/>')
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
<div class="s7">{grid()}<div class="down">▼</div>{CHIPS}<p class="plus">{T['s5_plus']}</p></div></section>''',
    f'''<section class="slide">{strip(1)}
<h1>{T['s6_title']}</h1>
<div class="s8">{waffle()}
<p class="legend"><span class="sw"></span>{T['s6_leg']}</p>
<p class="l2">{T['s6_line']}</p></div></section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s7_title']}</h1>{s7_fig()}
<p class="l2" style="margin-top:30px">{T['s7_offer']}</p></section>''',
    f'''<section class="slide">{strip(2)}
<h1>{T['s8_title']}</h1>{s8_fig()}
<p class="team">{T['s8_team']}</p></section>''',
    f'''<section class="slide">{strip(3)}
<h1 class="hot">{T['s9_title']}</h1>
<p class="concl">{T['s9_concl']}</p>
<p class="l1">{T['s9_q']}</p>
<p class="l1">{T['s9_try']}</p>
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
    f'''<section class="slide backup"><div class="strip"><span class="on">{T['backup']}</span></div>
<h1>{T['b3_title']}</h1>
<ul class="src">{''.join(f'<li>{x}</li>' for x in T['b3'])}</ul></section>''',
]

KO = [
    "볼 것: 제목. 실수(비교 집단이 다른 런)와 해결(시퀀싱 전 점검)을 첫 장에서 한 줄씩 — 요청도 미리.",
    "볼 것: ‘여러 시퀀싱 런’ 점선 칸. 싱가포르 숫자(GLOW 6,000+ · ASMP 수천)는 원문 확인 — ‘2,000명 · 18부위’는 쓰지 않음. ‘크면 런이 여럿’은 추론.",
    "볼 것: run 242 ≠ run 243. 0주 25 · 4주 25 모두 각각 한 런(75/75 확인). 원 논문 결론은 본문에서 말하지 않음(예비 B1 · 12/18 팀 결정: 예비 장으로 둠).",
    "볼 것: 점선 칸. 싱가포르 임상 검사실은 외부정도관리 결과를 책임자가 검토(보건부 FAQ) — 정확도. 연구 전용 검사실 면허 불요(Q7)는 줄일 후보.",
    "볼 것: ✗ 완전 교란 = 3장의 시험. 양식 · 가상 데이터는 한 줄로만.",
    "볼 것: 23칸. ‘흔하다’고 하지 않는다.",
    "볼 것: ① 칸. AMILI 는 칭찬 · 사실만(외부 시퀀싱 · 월 수백–수천 시료 · AWS 블로그 2023). 가격 숫자는 말하지 않음.",
    "볼 것: 타임라인의 ‘우리 점검’(설계 단계). 팀 줄은 팀이 채움.",
    "볼 것: 제목 = 요청. 유료 약속 질문 아님 — ‘누가 정하나 · 기록되나’ + 무료로 함께 써 보기.",
    "예비 — 질문이 나올 때만(12/18 팀 결정: 예비 장으로 둠 · 특정 회사 시험의 결론을 짚는 장). 원문 PMC8494714(재대조 ✅).",
    "예비 — ‘45.7 % 는 어떤 지표?’ 질문용(E93 · E94).",
    "예비 — 싱가포르 숫자의 출처 질문용(`싱가포르_확인_261218.md`).",
]

notes += [{"head": "B1 · " + T["b1_title"], "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0},
          {"head": "B2 · " + T["b2_title"], "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0},
          {"head": "B3 · " + T["b3_title"], "html": "<p>(질문이 나올 때만 · 대본 없음)</p>", "short": 0, "target": 0}]
for n, k in zip(notes, KO):
    n["ko"] = k

EXTRA_CSS = """
.nums{align-items:center}.big{font-size:44px;font-weight:700;line-height:1.05;margin-bottom:14px}.nums .ts{font-size:22px;margin-top:0}
.arr{font-size:54px;color:LINE;padding:0 4px}
.plus{font-size:22px;color:SUB;margin:18px 0 0}
.mk{font-size:23px;fill:INK}.hotmk{fill:ACCENT;font-weight:700}
.src{font-size:23px;line-height:1.45;padding-left:24px;margin:0}.src li{margin-bottom:12px}
"""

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

CSS += EXTRA_CSS.replace("ACCENT", ACCENT).replace("INK", INK).replace("SUB", SUB).replace("LINE", LINE)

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
