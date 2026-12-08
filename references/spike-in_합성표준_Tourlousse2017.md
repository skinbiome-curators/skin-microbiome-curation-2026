# spike-in(합성 16S 표준) — 무엇을 해 주고 무엇은 못 하나 · 07 에 비춰 보기

주 출처: **Tourlousse DM, Yoshiike S, Ohashi A, Matsukura S, Noda N, Sekiguchi Y.** *Synthetic spike-in standards for high-throughput 16S rRNA gene amplicon sequencing.*
***Nucleic Acids Research*** **2017;45(4):e23** · DOI [10.1093/nar/gkw984](https://doi.org/10.1093/nar/gkw984) · [PMC5389483](https://pmc.ncbi.nlm.nih.gov/articles/PMC5389483/) · CC BY-NC 4.0
확인 방법: **원문 직접 조회 — NCBI PMC 전문 XML(2026-12-09) · 본문 전체(약 8,200 단어)를 읽음** · 보충자료(Supplementary Data)는 열지 않음 ☐ · 다시 받는 곳: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=5389483&rettype=xml`(PMC 웹 페이지와 Europe PMC 는 12/8 · 12/9 에 접속이 막힘)
왜 읽었나: 연구원 A 가 internal control 아이디어를 얻을 논문으로 안내했다(근거장부 E88). 07 에 무엇이 없어서 원인을 가를 수 없었는지(E89 · E91 · E94)를 원문으로 확인한다.

작성 2026-12-09 · 대상: 2조 팀

---

## 0. 한 줄 요약

**spike-in 은 시료마다 검출한계(LOD)와 품질을 재고 절대량을 추정하게 해 준다. 그러나 이 논문은 배치 효과 보정 · 시약 오염 판별 · 피부(저바이오매스) 시료는 다루지 않았다.** 본문 낱말 검색: ‘batch’ 0번 · ‘skin’ 0번 · ‘low biomass’ 0번 · ‘contamin-’ 1번(앞으로 탐색할 일로만).

## 1. 무엇인가 — 실험 설계

- **12개 합성 16S 유전자.** 보존 영역은 실제 균 5종(E. coli 등)과 같고, 가변 영역은 인공 서열이다 → 「permitting unambiguous identification of spike-in sequences in 16S-seq read data from any microbiome sample」(초록).
- **넣는 때:** 「a defined amount of spike-in standards was added to the samples following cell lysis by bead beating」(재료와 방법) — 세포를 깬 뒤에 넣었다.
- **농도를 달리한 혼합물(staggered mixture):** 여러 spike-in 을 다른 양으로 섞어 넣고, 넣은 양과 리드 수의 관계(dose-response curve)를 시료마다 그린다.
- **시험한 시료:** mock community(구성을 아는 혼합 DNA) · 토양 1 · 활성 슬러지 2. 피부 · 저바이오매스 시료는 없다. 시퀀서는 Illumina MiSeq(2 × 250).

## 2. 해 주는 것 — 원문

| | 무엇 | 원문(그대로) | 위치 | 07 에 비춰 |
|:-:|---|---|---|---|
| ① | 시료마다 품질을 잰다 | 「A key benefit of spike-in controls, as compared to mock communities, is that the former are added directly to the sample(s) under investigation and hence better assess measurement performance and data quality on a per-sample basis.」 | Introduction | 시료 75개 어디에도 이런 기준이 없다 |
| ② | **시료마다 검출한계(LOD)** | 「The resultant dose-response curves can then be analyzed to gauge linearity of the assay and provide an estimate of the limit-of-detection (LOD) of the measurement.」 · 「the LOD was defined as the copy number for which at least a single read can be expected with 95% probability」 · 「estimated LODs ranged from 87 to 246 copies/reaction」 · 「a strong linear relationship existed between sequencing depth (total number of spike-in reads) and LOD」 | Results «Evaluation of staggered spike-in mixtures» | 2 · 4주에 6속이 거의 0 인 것이 ‘없음’인지 ‘검출한계 아래’인지 가를 수 없다(E91). 검출한계가 깊이와 함께 움직인다면, 07 은 시점마다 깊이가 달라(6속을 뺀 0주 12,012 · 4주 49,191 리드 — E94) 검출한계도 달랐을 수 있다(추정 — 논문은 mock 시료에서 보임) |
| ③ | **모든 시료에 같은 혼합물 → 라이브러리 사이 비교** | 「Addition of a common spike-in mixture to all samples permits assessment of measurement quantitativeness and consistency across libraries, including evaluation of the effect of read data processing.」 · 「it is therefore advisable to employ a common spike-in mixture for all samples to ensure optimal comparability」 | Results «Quantitative QC» · «Utilization … for absolute quantification» | 연구원 A 「모든 런에 공통적으로 넣었을 때 가능합니다」(E89)와 같은 방향. 07 에는 런을 잇는 공통 기준이 없다 |
| ④ | **절대량** — 상대 풍부도만 볼 때의 함정 | 「Interpretation of microbial community dynamics based on solely relative abundances can however be misleading because fluctuations in the absolute abundance of one species may cause an apparent change in the measured (relative) abundance of other species」 · 「staggered spike-in mixtures added at the point of DNA extraction enable concurrent estimation of absolute microbial abundances suitable for comparative analysis」 · 「Across primer sets and samples, 16S-seq-based estimates differed roughly 30% from those obtained by qPCR.」 | Introduction · Abstract · Results | 0주 리드의 중앙 58 % 가 6속이라(E94) 다른 속의 비율이 0주에서 눌려 보였을 수 있다 → 2 · 4주의 *Cutibacterium* ‘증가’가 절대량 증가인지 비율만의 변화인지 가를 수 없다(원리는 논문 Introduction · 07 에 적용한 것은 추정) |

## 3. 못 하는 것 · 한계 — 원문

- **배치 효과 보정 방법은 없다.** 본문에 ‘batch’ 가 한 번도 나오지 않는다. 라이브러리 사이 **점검(assessment)** 과 절대량으로의 **정규화(normalization)** 는 있지만, 런 차이를 빼는 보정 절차는 없다 → 연구원 A 가 말한 internal control 보정(E86)은 본인 설계이고(E88 — 자세한 방법은 비공개), 이 논문이 그 방법을 보여 주지는 않는다.
- **시약 오염 판별은 제안만.** 「The spike-ins may further be explored as tools to assure sample identity and lack of contamination, in an approach previously described as SASI-Seq (47)」(Conclusions). 시약 오염을 가리는 기준은 음성 대조다(Salter 2014 — [`오염_판별근거_Salter2014.md`](오염_판별근거_Salter2014.md)).
- **세포 파쇄 효율은 못 잡는다.** 「estimated quantities ought to be interpreted with caution since the spike-in standards do not account for cell lysis efficiency」
- **PCR 치우침이 모든 값에 번진다.** 「PCR bias resulting in skewed proportions of spike-in reads in the 16S-seq data will impact absolute quantities of all OTUs」 · mock 의 총량을 1.3–2배 크게 추정했다(Results).
- **세포 수가 아니다 — 같은 방법으로 처리한 시료끼리 비교용.** 「the approach described here provides absolute quantities that are most appropriately used for comparative analysis of taxon abundances across samples processed using the same methodology」
- **피부 시료 근거가 아니다.** 환경 시료에서 spike-in 리드는 전체의 16.5 ± 2.9 % 였다(Results). 피부처럼 균 DNA 가 적은 시료에 얼마를 넣어야 하는지는 이 논문에 없다.

## 4. 07 에 비춰 — 무엇이 없어서 원인을 가를 수 없었나

| 07 의 물음 | 가르려면 필요한 것 | 근거 | 07 에 |
|---|---|---|:-:|
| 6속이 2 · 4주에 거의 0 — 없음인가, 검출한계 아래인가 | 시료마다 검출한계 | 이 논문 ② · E91 | 없음 |
| 0주가 따로 떨어진 것 — 제품인가, 런 242 인가 | 시점을 런에 섞어 배정 + 모든 런에 같은 기준 | E50 「Do not confound batch with condition.」 · 이 논문 ③ · E89 | 없음(0주 = 런 242 · 4주 = 런 243) |
| 6속은 시약 오염인가, 실제 균인가 | 음성 대조(추출 · PCR 블랭크) | Salter 2014 · 이 논문은 제안만 | 없음(시료 정보 75행에 대조 행 없음) |
| *Cutibacterium* 증가는 절대량인가, 비율인가 | 절대량(spike-in · qPCR) | 이 논문 ④ | 없음 |

→ 07 의 ‘이 설계로는 가를 수 없다’(설계 층)를 받치는 근거가 원문으로 하나 더 섰다. 동시에 ‘런 차이 때문’이라고 말할 근거도 없다는 점이 분명해졌다(해석 층 — 지금기준 2절).

## 5. 우리 일에 쓰는 법 (제안 · 팀이 정함)

- **2절 · 덱 문구:** ‘spike-in 이 없어서’보다 구체적으로 — ‘시료마다 검출한계와 절대량을 잴 기준(spike-in)과 음성 대조가 없어서’.
- **시험계획 검토의 점검 항목 후보:** 모든 시료 · 런에 같은 spike-in 혼합물 · 음성 대조 · 시점을 런에 섞어 배정. 시험계획 검토를 상품으로 할지는 별개다(연구원 A — 일의 범위가 커짐 · E76).
- **한계를 함께 적는다:** 피부 시료 근거가 아니고, 배치 보정 방법도 아니다.
