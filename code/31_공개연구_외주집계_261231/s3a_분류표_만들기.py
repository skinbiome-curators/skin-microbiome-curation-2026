"""본문을 읽고 가른 결과를 분류표(results/6_공개연구_외주집계/s3_분류_261231.tsv)로 쓴다.

자동 분류 없이 문장을 읽고 갈랐다. 근거 문장은 원문에서 옮겨 적었고, 이 코드는 문장마다 그 논문 XML(공백을 하나로 모은 글 —
본문 · 감사의 글 · 저자 소속 · 저자 기여 · 자금 문단 포함)에 글자 그대로 있는지 확인한다. 하나라도 없으면 멈춘다.
읽은 범위: 처음엔 본문 · 감사의 글 · 12/31 독립 검토가 저자 기여 · 소속 · 자금 · 표 · 각주까지 다시 읽어 고친 것을 넣었다. 보조 자료는 읽지 않음.

분류 — 시퀀싱: 업체 · 업체로 보임(추정) · 대학·공공 시설 · 자기 기관(저자가 직접 했다고 적음) · 적지 않음 · 본문 없음 · 논문 못 찾음
       분석: 업체가 했다고 적음(방법 절 · 업체 소속 저자의 분석 기여) · 업체 도구·플랫폼·도움(분석 단계에서 업체 이름을 든 클라우드 · 앱 · 도구 ·
             도움 — 장비 회사 앱 포함) · 업체로 보임(추정) · 대학·공공 시설(저자 기여) · 적지 않음(도구만) · 본문 없음 · 논문 못 찾음
       회사 저자 · 회사 돈: 회사 소속 저자가 있거나 회사가 시험에 돈을 댔다고 적은 것(회사 이름 · 무엇) — 회사 쪽에서 보면 시험을 밖에 맡긴 외부 지출.
실행: python -I s3a_분류표_만들기.py <s2 가 XML 을 둔 폴더>
"""
import csv, os, re, sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, 'results', '6_공개연구_외주집계')
P = os.path.join(RES, 's2_원논문_261231.tsv')
OUT = os.path.join(RES, 's3_분류_261231.tsv')

NF, NB, SELF = '논문 못 찾음', '본문 없음', '자기 기관(저자가 직접 했다고 적음)'
TOOL, FAC_A, VEND_A = '업체 도구·플랫폼·도움', '대학·공공 시설(저자 기여)', '업체가 했다고 적음'
BR = '괄호 표기(장비 · 회사 이름을 괄호에 적음) — 업체에서 돌린 것으로 읽음'
# study: (시퀀싱, 시퀀싱 곳, 분석, 분석 곳, [근거 문장], 메모, 회사 저자 · 회사 돈, [회사 근거 문장])
C = {
 'PRJEB22907': (SELF, '', '적지 않음(도구만)', '', ['V4 paired-end sequencing [70] was performed using Illumina HiSeq (La Jolla, CA).', 'GH, TS, KS, and CB contributed to the 16S rRNA sequencing.'], '저자 기여에 저자가 시퀀싱했다고 적음 · 원 논문은 2차 번호(ERP104625)로 적음(검토 확인)', '', []),
 'PRJEB27311': ('적지 않음', '', '적지 않음(도구만)', '', ['Their relative abundance was explored through 16S amplicon sequencing via Illumina MiSeq'], '자체로 보임(추정 · 「our in-house-generated data」)', '회사 관계(YUN NV — 연구 뒤 세운 회사 · 자금은 공공)', ['was funded as a biotech company focusing on probiotics for the skin after the scientific studies mentioned in this paper', 'This work was funded by grants from the Flanders Agency for Innovation & Entrepreneurship']),
 'PRJEB44885': ('적지 않음', '', TOOL, '3BIGS', ['The PCR products were used to construct 16S rDNA gene libraries according to guidelines for sequencing on the MiSeq System (Illumina Inc.).', 'The authors would like to thank 3BIGS Co., Ltd. (South Korea) for technical assistance during the analysis of sequencing data.'], '07 · 분석 도움은 감사의 글 — 돈을 받은 일인지는 문장으로 알 수 없음', 'LG H&H(저자)', ['R&D Center LG Household and Health Care Ltd']),
 'PRJNA1015385': (NF, '', NF, '', [], '', '', []),
 'PRJNA1126159': ('업체', 'Genomed', '적지 않음(도구만)', '', ['was performed by Genomed S.A. (Warsaw, Poland)', 'Preliminary data analysis was performed on a MiSeq System'], '1차 분석은 MiSeq Reporter 로 했다고 적음 — 장비가 업체에 있으니 업체 쪽일 수 있음(추정)', '', []),
 'PRJNA1271780': ('대학·공공 시설', 'University of Liverpool Center for Genomics Research', '적지 않음(도구만)', '', ['DNA sequencing was completed at the Center for Genomics Research, University of Liverpool.'], '', 'Croda(자금 · 저자)', ['We acknowledge funding from the Biotechnological and Biological Sciences Research Council (BBSRC) and Croda.', 'Croda Europe Ltd']),
 'PRJNA1559233': (NF, '', NF, '', [], '', '', []),
 'PRJNA495639': ('업체', 'RTL Genomics', VEND_A, 'RTL Genomics', ['Samples were heat inactivated and shipped to RTL Genomics, a division of Research and Testing Laboratory (Lubbock, TX) for microbial diversity sequencing.', 'each sample was run through RTL Genomic’s analysis pipeline', 'formal analysis, J.E.W.', 'RTL Genomics, Research and Testing Laboratory, Lubbock'], 'DNA 추출도 업체 쪽에서 한 것으로 읽힘(추정) · 업체 직원이 공동 저자로 분석을 맡음 — 공동 연구일 수도 있음(추정)', 'RB(후원 · 저자)', ['The study was sponsored by RB (M1516-012-v1.0)', 'Reckitt Benckiser LLC, Montvale']),
 'PRJNA640303': ('대학·공공 시설', 'Technion Genome Center', TOOL, 'Illumina BaseSpace', ['16 S rRNA gene amplification and sequencing were carried out at the Technion’s Genome Center.', '16 S rRNA gene Metagenomics app on the Illumina BaseSpace sequence hub', 'Here, we investigate the manipulation of mice skin microbiota using B. subtilis incorporated into a supportive Pluronic F-127 hydrogel formulation.'], '쥐 실험 — 사람 피부 연구가 아님(48건 목록 E104 쪽 문제)', '', []),
 'PRJNA757525': ('적지 않음', '', '적지 않음(도구만)', '', ['Post-sequencing data analysis and a taxonomic classification were performed following the Quantitative Insights Into Microbial Ecology (QIIME) version 1.8 pipeline'], '시퀀싱 장소는 보조 자료에 있을 수 있음(보조 자료는 읽지 않음) · 회사 저자 2명 — 회사는 설계 · 자료 수집 · 분석에 역할이 없었다고 적음', 'Johnson & Johnson(자금 · 저자)', ['These studies and medical writing support were funded by Johnson & Johnson (China) Ltd.', 'Translational Science Asia Pacific, Shanghai Technology and Research Center, Johnson & Johnson (China) Ltd.', 'are employees of Johnson & Johnson, which provided support in the form of salaries for these two authors but did not have any additional role in the study design, data collection and analysis']),
 'PRJNA757535': ('적지 않음', '', '적지 않음(도구만)', '', ['Post-sequencing data analysis and a taxonomic classification were performed following the Quantitative Insights Into Microbial Ecology (QIIME) version 1.8 pipeline'], '시퀀싱 장소는 보조 자료에 있을 수 있음(보조 자료는 읽지 않음) · 회사 저자 2명 — 회사는 설계 · 자료 수집 · 분석에 역할이 없었다고 적음', 'Johnson & Johnson(자금 · 저자)', ['These studies and medical writing support were funded by Johnson & Johnson (China) Ltd.', 'Translational Science Asia Pacific, Shanghai Technology and Research Center, Johnson & Johnson (China) Ltd.', 'are employees of Johnson & Johnson, which provided support in the form of salaries for these two authors but did not have any additional role in the study design, data collection and analysis']),
 'PRJNA902366': ('업체', 'RTL Genomics; CosmosID', VEND_A, 'Clarity Genomics; RTL Genomics', ['V1-3 region of 16S rRNA gene sequencing was conducted by RTL Genomics (Lubbock, Texas) (21).', 'Shotgun metagenomic sequencing was conducted by CosmosID (Germantown, Maryland).', 'integrated microbiome-metabolome data analysis was conducted by Clarity Genomics, Inc. (San Diego, California).', 'Taxonomic classification was performed using an RTL Genomics classifier'], '시험은 시험기관(ProDERM)이 함 · 회사가 업체 쪽 저자(Clarity · RTL)에게 분석 기여의 대가를 냈다고 적음(액수 없음) — 읽은 32편 가운데 대가를 적은 유일한 논문', 'Colgate-Palmolive(저자 · 업체 쪽에 대가)', ['Palmolive Company, Piscataway', 'were compensated by Colgate-Palmolive for their contributions to the mass spectrometry data acquisition and analysis', 'CT is the employee of RTL Genomics and was compensated by Colgate-Palmolive for the contribution to 16S sequencing analysis.']),
 'PRJDB18292': (NB, '', NB, '', [], '논문은 있으나 공개 본문 없음', '', []),
 'PRJEB13307': (NB, '', NB, '', [], '논문은 있으나 공개 본문 없음', '', []),
 'PRJEB17696': ('적지 않음', '', '적지 않음(도구만)', '', ['Samples were processed for DNA and subject to 16S rRNA gene PCR and sequencing of the V4 region.'], '', '', []),
 'PRJEB27442': ('업체', 'BaseClear', TOOL, 'BaseClear', ['multiplexed and sequenced on an Illumina MiSeq machine with paired-end 300 cycles protocol and indexing, by BaseClear B.V. (Leiden, The Netherlands).', 'Illumina sequencing data was quality checked and demultiplexed by BaseClear standards', 'Statistical tests were performed by custom, in-house Python scripts'], '업체는 품질 확인 · 나누기까지 · 통계는 연구팀', '', []),
 'PRJEB31199': ('적지 않음', '', '적지 않음(도구만)', '', ['and amplicons were purified and sequenced using the Illumina MiSeq platform.', 'ERP113722'], '원 논문은 2차 번호 ERP113722 로 적음 · 원본 표 제목이 90자에서 잘려 처음엔 못 찾음(검토가 찾음)', '', []),
 'PRJEB41628': ('적지 않음', '', '적지 않음(도구만)', '', ['sequenced on a MiSeq instrument using a 600 cycle V3 kit (Illumina Inc., San Diego, CA, USA).'], '', '', []),
 'PRJEB41859': (NB, '', NB, '', [], '논문은 있으나 공개 본문 없음', '', []),
 'PRJEB46105': ('적지 않음', '', '적지 않음(도구만)', '', ['DNA extraction and amplicon sequencing were performed as described previously (21).'], '방법은 앞선 논문(21) 참조', '', []),
 'PRJEB66184': ('적지 않음', '', '적지 않음(도구만)', '', ['each well contained a unique primer pair of Access Array primers containing Illumina sequencing adapters'], '', '', []),
 'PRJEB66726': ('적지 않음', '', '적지 않음(도구만)', '', ['on an Illumina MiSeq instrument', 'Swabs were brought to the Microbiology and Virology Laboratory of San Gallicano Institute'], '시료를 저자 기관 실험실로 옮겼다는 문장만 있음 · 자체로 보임(추정)', '', []),
 'PRJEB75532': ('적지 않음', '', '적지 않음(도구만)', '', ['Pooled amplicon libraries were sequenced on a MiSeq instrument (Illumina Inc., San Diego, CA USA).'], '', '', []),
 'PRJEB75533': ('적지 않음', '', '적지 않음(도구만)', '', ['Pooled amplicon libraries were sequenced on a MiSeq instrument (Illumina Inc., San Diego, CA USA).'], '', '', []),
 'PRJNA1014787': ('업체', 'BGI', TOOL, 'BGI', ['Suitable libraries were sequenced on the HiSeq platform (BGI, Shenzhen, China).', 'We thank BGI Genomics (www.bgi.com) for support in providing Bioinformatics tools.'], BR, '', []),
 'PRJNA1144678': ('업체', 'Macrogen', '적지 않음(도구만)', '', ['the pooled libraries were sequenced using the Illumina MiSeq system (Macrogen, Seoul, South Korea).'], BR, 'SZCO Cosmetic(자금 · 저자) · Biodome(저자 · 회사로 보임)', ['This study was funded by SZCO Cosmetic (grant number: 1403–20210046).', 'SZCO Cosmetic, Bucheon, South Korea', 'Biodome Co., Wonju, South Korea']),
 'PRJNA1225120': (NF, '', NF, '', [], '', '', []),
 'PRJNA1285305': ('업체', 'Novogene', '적지 않음(도구만)', '', ['platform by an external company (Novogene Bioinformatics Technology Co. Ltd., Beijing, China).'], '', 'Johnson & Johnson(자금)', ['This research was funded by Johnson and Johnson Pharmaceutical Research and Development.']),
 'PRJNA1295847': ('업체', 'Majorbio', TOOL, 'Majorbio', ['Amplicons were sequenced on an Illumina MiSeq PE300 platform (Shanghai Majorbio Bio-Pharm Technology Co. Ltd.).', 'Subsequent analyses were carried out on the Majorbio Cloud Platform (www.majorbio.com).'], BR, '', []),
 'PRJNA1378165': ('적지 않음', '', TOOL, 'One Codex', ['Skin microbiome profiling was performed using the CE-IVD-certified Microbiome Plus Panel Long Kit (4bases, Manno, Switzerland)', 'analyzed using the One Codex platform for taxonomic classification'], '업체 키트를 씀 · 어디서 돌렸는지는 적지 않음 · One Codex 가 회사라는 것은 논문에 없음(추정)', '', []),
 'PRJNA1492052': (NF, '', NF, '', [], '', '', []),
 'PRJNA1497343': (NB, '', NB, '', [], '프리프린트(Research Square · doi 10.21203/rs.3.rs-10247435/v1) · 공개 본문을 받지 못함 · 제목으로 고름', '', []),
 'PRJNA1521571': ('적지 않음', '', '적지 않음(도구만)', '', ['Shotgun metagenomic sequencing was performed to classify individual reads into their corresponding taxa', 'Raw sequencing data for all samples were provided in FASTQ format.'], '자료를 누군가에게서 받은 것으로 읽히나 곳을 적지 않음(추정)', '', []),
 'PRJNA383404': (NB, '', NB, '', [], 'XML 에 본문 절이 없음', '', []),
 'PRJNA390784': (SELF, '', '적지 않음(도구만)', '', ['The paired-end sequencing of the libraries was performed on a MiSeq sequencer (Illumina, Inc., USA).', 'Performed the 16S rRNA gene library preparation and sequencing P.E.S.S., B.K., M.P.R., M.F.D., P.S.C. and A.O.C.'], '저자 기여에 저자가 시퀀싱했다고 적음', '', []),
 'PRJNA395539': ('적지 않음', '', '적지 않음(도구만)', '', ['PCR and sequencing of the V1V3 hypervariable region was performed using 300-bp paired end chemistry and barcoded primers (27F, 534R) on the Illumina MiSeq platform.'], '', '', []),
 'PRJNA488995': (NF, '', NF, '', [], '후보 논문 PMID 31826981(2019 · 공개 본문 없음)을 검토가 BioProject 설명으로 찾음 — 번호를 대조할 수 없어 넣지 않음(추정)', '', []),
 'PRJNA559803': (NF, '', NF, '', [], '', '', []),
 'PRJNA635382': (NF, '', NF, '', [], '', '', []),
 'PRJNA724864': (NF, '', NF, '', [], '후보 논문 PMID 34461127(2022 · 공개 본문 없음)을 검토가 BioProject 설명으로 찾음 — 번호를 대조할 수 없어 넣지 않음(추정)', '', []),
 'PRJNA759575': ('적지 않음', '', '적지 않음(도구만)', '', ['Samples were cleaned again and sequenced on an Illumina MiSeq with 300 paired-end sequencing'], '', '', []),
 'PRJNA780694': (NF, '', NF, '', [], '후보 논문 PMID 36514876(2023 · 공개 본문 없음)을 검토가 BioProject 설명으로 찾음 — 번호를 대조할 수 없어 넣지 않음(추정)', '', []),
 'PRJNA810339': ('업체로 보임(추정)', 'Zymo Research', '업체로 보임(추정)', 'Zymo Research', ['Bacterial DNA extraction, 16S rRNA gene V1-V3 sequencing and taxonomic annotation were performed using ZymoBIOMICS pipeline.', 'Taxonomy was assigned with the Zymo Research Database, a 16S database that is internally designed and curated, as reference.', 'Carolinas Medical Center'], "'pipeline' 으로 적어 업체 서비스인지 자기 실험실에서 업체 키트 · 절차를 쓴 것인지 문장만으로는 가를 수 없음 · 저자는 모두 Carolinas Medical Center 쪽 · Zymo 직원은 저자가 아님 · 통계는 저자가 함(저자 기여 「Data analysis」) — '업체로 보임'은 분류 단계까지 · 「internally designed and curated」는 업체 쪽 글투로 보임(추정)", 'Cardinal Health(일부 자금)', ['Cardinal Health partially funded this study.']),
 'PRJNA853302': ('대학·공공 시설', 'University of Illinois at Chicago Genome Research Core', FAC_A, 'University of Illinois at Chicago; Rush University', ['Library preparation, pooling, and sequencing were performed at the Genome Research Core within the Research Resources Center at the University of Illinois at Chicago', 'Genomic DNA was prepared for sequencing using a two-stage amplicon sequencing workflow, as described previously (28).', 'Formal Analysis: GE, MB, DS, and SG', 'Genome Research Core, University of Illinois at Chicago', 'Genomics and Microbiome Core Facility, Rush University Medical Center'], '시설 문장은 tuf2 절 · 16S 는 「as described previously (28)」— 같은 시설로 읽음 · 분석 기여 저자 4명 가운데 2명(DS · SG)이 두 대학 시설 소속', '', []),
 'PRJNA893828': (SELF, '', '적지 않음(도구만)', '', ['16S rRNA sequencing (B.H., T.H.)'], '저자 기여에 저자가 시퀀싱했다고 적음', '', []),
 'PRJEB20777': (SELF, '', '적지 않음(도구만)', '', ['R.S., R.F. and C.D. produced the 16S rRNA gene amplicon data', 'Samples were collected and analysed together as a single batch'], '저자 기여에 저자가 시퀀싱 자료를 만들었다고 적음 · 시료를 한 묶음으로 함께 분석했다고 적음(배치 문제와 관련)', '', []),
 'PRJNA688574': (NF, '', NF, '', [], '후보 PMC8061468 이 있으나 본문에 번호가 없고 등록 시기가 맞지 않아 넣지 않음(검토)', '', []),
 'PRJDB16177': (NF, '', NF, '', [], '', '', []),
 'PRJNA1034158': ('적지 않음', '', '적지 않음(도구만)', '', ['was sequenced on an Illumina MiSeq with 2 × 300 bp paired-end read chemistry (Illumina) (Fadrosh et al., 2014).'], '저자가 모두 LG H&H · 라이브러리부터 MiSeq 적재까지 직접 적음 — 자체로 보임(추정)', 'LG H&H(저자 · 자금)', ['This study was supported by a grant funded by LG H&H.']),
 'PRJNA788575': (SELF, '', '적지 않음(도구만)', '', ['The V1–V2 region of the 16S rRNA gene was amplified and sequenced on the MiSeq platform (Illumina, San Diego, CA, USA).', 'We sequenced the 16S rRNA gene V1–V2 region', 'McDonnell Genome Institute'], '본문에 저자가 시퀀싱했다고 적음 · 저자 소속에 대학 유전체 연구소(McDonnell Genome Institute)가 있음 — 자기 기관으로 읽음(보조 자료 안 읽음)', '', []),
}

def norm(xml_bytes):
    root = ET.fromstring(xml_bytes)
    return re.sub(r'\s+', ' ', ''.join(root.itertext()))

def main(xml_dir):
    sys.stdout.reconfigure(encoding='utf-8')
    rows = list(csv.DictReader(open(P, encoding='utf-8'), delimiter='\t'))
    assert {r['study'] for r in rows} == set(C), (set(C) ^ {r['study'] for r in rows})
    bad = []
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['study', '층', '같은 시험', 'pmcid', '본문', '시퀀싱', '시퀀싱 곳', '분석', '분석 곳', '근거 문장', '메모', '회사 저자 · 회사 돈', '회사 근거 문장'])
        for r in rows:
            s, sp, a, ap, qs, memo, co, cq = C[r['study']]
            if qs or cq:
                t = norm(open(os.path.join(xml_dir, r['pmcid'] + '.xml'), 'rb').read())
                for q in qs + cq:
                    if q not in t:
                        bad.append((r['study'], q[:80]))
            w.writerow([r['study'], r['층'], r['같은 시험'], r['pmcid'], r['본문'], s, sp, a, ap, ' ‖ '.join(qs), memo, co, ' ‖ '.join(cq)])
    if bad:
        for b in bad: print('원문에 없음 —', b)
        os.remove(OUT); sys.exit(1)
    print('분류표 씀 ·', len(rows), '줄 · 근거 문장 모두 원문에 있음')

if __name__ == '__main__':
    main(sys.argv[1])
