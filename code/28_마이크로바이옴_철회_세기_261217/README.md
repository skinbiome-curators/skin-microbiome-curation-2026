# 28 마이크로바이옴 논문 철회 사유 세기 (2026-12-17)

**물음:** 출판사가 마이크로바이옴 논문에서 실제로 본 손해(철회)는 사기형(논문 공장 · 심사 조작 · 표절 등)인가, 자료 · 분석의 질 때문인가? — ‘학술지 · 출판사용 서열 자료 점검’ 후보(C6)를 판정하려고 셌다(`../../references/3_시장_수요/발산후보_원문확인_20261217.md` 3절).

## 세는 규칙 (12/17)

- 자료: Crossref 공개 Retraction Watch 자료 `retraction_watch.csv`(https://gitlab.com/crossref/retraction-watch-data · 12/17 받음 · 74,766줄 · 가장 늦은 철회일 2026-12-07). 저장소에 넣지 않았다(약 69 MB) — 같은 주소에서 다시 받는다.
- 뽑기: 제목에 microbiom · microbiota · 16S rRNA/rDNA · metagenom · mycobiom · virome.
- 사유는 Retraction Watch 분류 그대로 쓰고, 스크립트 안 두 낱말 묶음으로 나눔 — **질**(Error in Data · Error in Analyses · Contamination · Unreliable Data/Results · Concerns/Issues About Data 등) · **사기형**(Paper Mill · Fabrication · Falsification · Manipulation · Duplication · Plagiarism · Peer Review · Computer-Generated 등).

## 실행

`python a1_철회_세기.py <retraction_watch.csv> ../../results/4_마이크로바이옴_철회`
— 필요한 것: Python 3 · pandas · 몇 초.

## 결과 (12/17 · `../../results/4_마이크로바이옴_철회/`)

- 제목 뽑기 156줄: 철회 110 · 우려 표명 44 · 기타 2.
- 철회 연도: 2022 11 · 2023 21 · 2024 24 · 2025 15 · 2026 8.
- **철회 110 중 사기형 사유가 있는 것 67 · 질 사유만 있는 것 17 · 둘 다 없는 것 26.**
- 질 사유만 17건 가운데 엽록체 16S · 가설 논문 · 문헌 고찰 · 배양 연구처럼 서열 자료와 무관해 보이는 것을 빼면 10건 안팎 — **제목만 보고 나눈 것(추정)**. 여기에 Nature 2024 종양 마이크로바이옴 철회(근거장부 E116)가 들어 있다.
- 피부 낱말이 든 것 2건 — 둘 다 질 사유가 아님(심사 조작 · 표절).

## 한계

- 제목 낱말로만 뽑음 — 본문에서만 마이크로바이옴을 다룬 논문은 빠짐.
- 철회는 극단만 셈 — 질 문제는 철회까지 잘 가지 않는다(서열 공개 최소 기준 미달이 절반이라는 보고와 견줌 · 근거장부 E134).
