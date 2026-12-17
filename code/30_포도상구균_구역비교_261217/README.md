# 30 16S 증폭 부위별 포도상구균 종 구분 (2026-12-17)

**물음:** 16S V3–V4 · V4 구간으로 포도상구균 종(*S. aureus* · *S. epidermidis* · *S. capitis* · *S. hominis* · *S. haemolyticus*)이 갈리나? — 국가 사업 피부 표준물질의 포도상구균 3종(근거장부 E146)을 16S 로 종 수준 채점할 수 있는지 보려고.

## 방법

- NCBI RefSeq 16S 표적 유전자 모음(BioProject 33175)에서 종마다 기준 서열 1개(E-utilities).
- 업계 프라이머로 잘라 낸 사이 구간(프라이머 뺌)의 편집 거리(치환 · 삽입 · 삭제 각 1):
  - V3–V4: Illumina 16S 안내서(15044223 B) 「CCTACGGGNGGCWGCAG」 · 「GACTACHVGGGTATCTAATCC」
  - V4: Earth Microbiome Project 515F 「GTGYCAGCMGCCGCGGTAA」 · 806R 「GGACTACNVGGGTWTCTAAT」
- 국가 사업 운영 가이드라인은 16S 프라이머를 정하지 않음(ITS 만 있음).

## 실행

`python a1_구역비교.py ../../results/5_포도상구균_구역비교` — Python 3 표준 라이브러리 · 인터넷(NCBI) · 1분 안

## 결과 (12/17 · `../../results/5_포도상구균_구역비교/`)

- 기준 서열: *S. aureus* NR_037007.2 · *S. epidermidis* NR_113957.1 · *S. capitis* NR_117006.1 · *S. hominis* NR_041323.1 · *S. haemolyticus* NR_036955.1
- **V4(253 bp): *aureus* · *epidermidis* · *capitis* · *hominis* 서로 차이 0** · *haemolyticus* 와 2.
- V3–V4(427 bp): 1–5 염기 차이 · *epidermidis* – *capitis* 1 · *aureus* – *epidermidis* 3 · *aureus* – *capitis* 4.
- 전체 16S 비교는 기준 서열 일부가 부분 서열(1,288–1,552 bp)이라 끝부분 차이가 부풀려져 해석하지 않음.
- 한계: 종마다 기준 서열 1개 — 균주 · 한 유전체 안 16S 여러 벌 차이 · 실제 읽기 오류 · 분류 데이터베이스 영향은 안 봄. NCBI 가 새 서열을 올리면 첫 번째 검색 결과가 바뀔 수 있음.
