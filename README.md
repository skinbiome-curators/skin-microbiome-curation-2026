# 피부 마이크로바이옴 큐레이션 — 2조 (2026)

동의대학교 바이오헬스 혁신융합대학사업단 2조 · 공개 피부 마이크로바이옴 자료를 다시 분석해, 시험 결과를 잘못 읽게 만드는 설계 · 측정 문제를 찾고 그것을 사업 계획으로 다듬고 있습니다.

> **In English** — We re-analyse public skin microbiome data to find design and measurement problems that can mislead trial results (reagent contamination, sequencing-run batch effects, compositional bias). In one public cosmetic trial, baseline and week-4 samples were read in different sequencing runs, so the product effect cannot be separated from the run. We are now writing a business plan; who would pay for this work is still an open question. Documents are in Korean.

## ▶ 지금 어디에 있나

**[`지금/현재상황.md`](지금/현재상황.md)** — 한 장으로: 문제 · 근거 · 열린 물음 · 정한 것 · 약속 · 할 일. 늘 최신으로 다시 씁니다.

- 문제(설계 · 측정)는 근거로 섰습니다 — 공개 화장품 시험 07 다시 보기 · 현업 답 · 원문 확인.
- 돈을 낼 사람과 ‘왜 우리인가’는 아직 비어 있습니다 → [`지금/사업방향_고민.md`](지금/사업방향_고민.md)(입구 후보 A–D · 정하지 않음).
- 팀이 정할 것 다섯 → [`지금/팀회의_결정다섯.md`](지금/팀회의_결정다섯.md).
- 29일 피칭 실습 · 싱가포르 발표까지 역할 분담 · 매일 맞추기 → [`지금/역할분담.md`](지금/역할분담.md).

## 저장소 지도

| 폴더 | 무엇 | 고치나 |
|---|---|---|
| `지금/` | 지금 상황 · 고민 · 팀이 정할 것 | 늘 최신으로 다시 씀 |
| `사업계획/` | 사업 계획서 · 런 기록 양식 · 해외 제안 · 발표 초안(방향 ‘가’ · 팀 확인 전) — 안내는 [`사업계획/README.md`](사업계획/README.md) | 판 번호를 올리며 더함 |
| `references/` | **근거장부**(근거 E · 업계 말 T · 아이디어 카드 I) · 원문 확인 기록 — 안내는 [`references/README.md`](references/README.md) | 근거가 생기면 더함 |
| `code/` · `data/` · `results/` | 분석 코드 1–25 · 공개 자료 · 결과 — 안내는 [`results/README.md`](results/README.md) | 분석할 때 |
| `검증/` | 검수 · 독립 검토 기록(날짜별) | 더하기만 |
| `기록/` | 지나간 단계의 문서(얼려 둠) — 안내는 [`기록/README.md`](기록/README.md) | 고치지 않음 |

## 걸어온 길

| 언제 | 무엇 | 기록 |
|---|---|---|
| 9월 무렵 | 온라인 멘토링 1 · 2회차(2회차는 9월) | `기록/1_온라인멘토링/` |
| 10/10 전 | 중간 발표(날짜는 발표 자료 확인) | `기록/2_중간발표/` |
| 10/10 | 최종 발표 — 민감 피부 판별 패널 · 패널 시퀀싱 분석 서비스 | `기록/3_최종발표_1010/` |
| 11/7 | 경진대회 — 피부 마이크로바이옴 데이터의 신뢰성 검증과 관문 기반 서비스 | `기록/4_경진대회_1107/` |
| 11/12–12/15 | 위원 피드백 뒤 방향 다시 보기 · 연구자 · 현업 문의 | `기록/5_경진대회뒤_1112-1215/` |
| 12/16 | 저장소 정리 — 옛 과정 문서 94개 지움(git 이력에 있음) · 나머지는 `기록/` 으로 | `기록/README.md` |

## 다시 실행하기

```bash
cd code
python 1_분석표_생성.py      # data/ → results/
python 2_게이트_판정.py      # 이어서 3 … 13번을 번호 순서대로
```

- Python 3만 있으면 됩니다(외부 라이브러리 없음). 13개 전체가 약 9분 걸립니다(2026-10-07 · Windows).
- 판정을 점검 · 보강한 추가 분석 **14–23** 도 `code/` 에 있습니다. 20–23 은 numpy · scipy · statsmodels · scikit-learn · joblib 이 필요합니다 — 순서와 주의점은 `기록/3_최종발표_1010/판정표_상세.md` «재실행».
- 11월 효능 판정 시범 **24**(`code/24_효능판정_시범_261017.py`)는 scipy · matplotlib 이 필요하고, ENA 에서 FASTQ 머리줄을 받아 `results/1_07_효능시험_점검/효능판정_시범_런번호.tsv` 에 저장합니다(있으면 다시 받지 않음). 한 번 실행에 약 2분 · 메모리 0.05 GB 미만(2026-10-17).
- 07 런 효과 PERMANOVA **25**(`code/25_런효과_PERMANOVA_261209.py`)는 numpy · pandas · matplotlib 이 필요하고, `data/07_skincare_16S_genus_count.tsv`(원시 리드 수)와 24 의 `results/1_07_효능시험_점검/효능판정_시범_런번호.tsv` 를 읽습니다. 한 번 실행에 약 10초(2026-12-09).
- 공개 피부 시험 런 겹침 **26**(`code/26_공개시험_런겹침_261216/` · s0–s4)은 Python 표준 라이브러리만 필요합니다. s2 는 ENA 에서 FASTQ 머리줄을 받아 쌓고(받은 것은 건너뜀 · 12/16 약 32분), s4 판정은 몇 초입니다 — 순서와 기준은 그 폴더의 README.
- 입력 파일이 그대로인지 확인: `cd data && sha256sum -c SHA256SUMS`
- 전체 목록과 주의점: [`기록/3_최종발표_1010/판정표_상세.md` «재실행»](기록/3_최종발표_1010/판정표_상세.md#재실행)

## 출처 · 라이선스

- **595명:** 원 논문 2편 — *Front Cell Infect Microbiol* 2025 · *mSystems*(AAML) · 원자료 EGA `EGAS00001007334`
- **42명:** Keum HL 외, *Microorganisms* 2020;8(7):1032 ([PMC7409107](https://pmc.ncbi.nlm.nih.gov/articles/PMC7409107/))
- 나머지 코호트: 수업에서 제공한 공개 코호트 모음
- 문헌 노트(`references/`)는 원문을 직접 확인한 기록입니다.
- **라이선스:** `LICENSE`(Apache 2.0)는 **우리가 쓴 코드와 문서**에 적용됩니다. `data/` 의 자료와 멘토링 녹취는 각 원 출처의 조건을 따릅니다.
- **AI 활용:** 질문 · 관문 설계 · 판정 · 검증 기준은 사람이 정했고, AI는 코드 작성과 부족한 배경지식(자료) 찾기에 썼습니다. 핵심 수치는 입력 자료에서 다시 계산해 대조하고, 문헌 인용은 원문을 직접 연 것만 근거로 씁니다 — 작업 규칙 `그록 프롬프트.txt` · AI 가 같은 자료에서 무엇을 찾는지 직접 시험한 기록 `검증/AI비교시험_261113/`.

## 팀

동의대학교 바이오헬스 혁신융합대학사업단 2조 · 2026
