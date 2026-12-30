"""s1 결과에서 연구마다 원 논문을 고르고, Europe PMC 본문(XML)을 받아 방법 절에서 '맡긴 곳' 후보 문장을 뽑는다.

원 논문 고르기: BioProject 제목과 논문 제목의 낱말 겹침(Jaccard)이 가장 큰 것 · 0.25 미만이면 '확인 필요'로 표시(사람이 직접 봄).
본문: NCBI efetch(db=pmc · rettype=xml)로 받고, 안 되면 Europe PMC fullTextXML — 12/31 시험에서 Europe PMC 가 07 논문에 500 오류를 내서 순서를 바꿈. 받은 XML 은 저장소 밖
  인자로 준 폴더에 두고(믿지 않는 자료로 다룸), 저장소에는 뽑은 문장만 남긴다.
뽑는 문장: 방법 · 재료 절(제목에 method · material · experimental · procedure · sequencing 이 든 절)의 문장 가운데
  업체 이름 · 'performed by' 같은 맡김 표현 · 'core facility' 같은 시설 표현이 든 것.
결과: results/6_공개연구_외주집계/s2_원논문_261231.tsv · s2_방법절_후보문장_261231.tsv
실행: python -I s2_본문받기_방법절뽑기.py <XML 을 둘 폴더>
"""
import csv, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, 'results', '6_공개연구_외주집계')
S1 = os.path.join(RES, 's1_논문찾기_261231.tsv')
OUT_P = os.path.join(RES, 's2_원논문_261231.tsv')
OUT_S = os.path.join(RES, 's2_방법절_후보문장_261231.tsv')
UA = {'User-Agent': 'skin-microbiome-study-tally/0.1'}

COMPANY = (r"Macrogen|Novogene|BGI\b|Beijing Genomics|Majorbio|Personalbio|Personal Biotechnology|Biomarker Technolog|Allwegene|"
           r"Gene ?Denovo|LC[- ]?Bio|Sangon|GENEWIZ|Azenta|Microbiome Insights|ChunLab|Chunlab|CJ Bioscience|DNA ?Link|Theragen|"
           r"Zymo|CD Genomics|MR ?DNA|Molecular Research LP|Eurofins|LGC|Admera|Psomagen|SeqCenter|SeqCoast|Biozeron|Magigene|"
           r"OE Biotech|Oebiotech|Annoroad|Genesky|Realbio|Biotree|Wekemo|Igenebook|Rhonin|Lifesensors|GATC|Mr\.? ?DNA|"
           r"Novaseq service|ezbiome|Ezbiome|uBiome|Diversigen|CosmosID|Baseclear|BaseClear|Genotypic|Integragen|IntegraGen|"
           r"Biofidal|Microsynth|StarSEQ|IGA Technology|Genome Quebec|Génome Québec|McGill|LifeSequencing|Eurofins Genomics")
ORG = r"Co\.,? ?Ltd|Ltd\b|Inc\b|GmbH|S\.A\.|Corporation|company|commercial(ly)?|service provider|sequencing service"
FAC = r"core facility|sequencing (facility|center|centre|core|platform)|genomics (core|facility|center|centre|platform)|genome center|genome centre"
ACT = r"performed by|carried out by|conducted by|sequenced (by|at)|provided by|outsourc|undertaken by|done by|processed by|analy[sz]ed by|submitted to|sent to"
PAT = re.compile(rf"({COMPANY})|({ORG})|({FAC})|({ACT})", re.I)
SEC = re.compile(r"method|material|experimental|procedure|sequenc|analys|bioinformat", re.I)

ABBR = re.compile(r"\b(Co|Ltd|Inc|Corp|Dr|Fig|Figs|No|vs|approx|et al|e\.g|i\.e|Ltda|Pty|Bio|St)\.", re.I)
CTX = re.compile(r"sequenc|librar|amplicon|16S|ITS\b|metagenom|bioinformat|MiSeq|NovaSeq|HiSeq|NextSeq|Ion Torrent|PacBio|Illumina|BGISEQ|DNBSEQ|reads?\b|OTU|ASV|QIIME|DADA2|analy[sz]", re.I)

def split_sent(text):
    prot = ABBR.sub(lambda m: m.group(0).replace('.', '\u2024'), text)
    return [s.replace('\u2024', '.') for s in re.split(r'(?<=[.;])\s+(?=[A-Z])', prot)]

def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or '').lower()) if len(w) > 2}

def jacc(a, b):
    A, B = words(a), words(b)
    return len(A & B) / len(A | B) if A and B else 0.0

def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(2 + 2 * k)
    raise err

def text_of(el):
    return re.sub(r'\s+', ' ', ''.join(el.itertext())).strip()

def method_sentences(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = []
    body = root.find('.//body')
    if body is None:
        return out, False
    def walk(sec, path):
        t = sec.find('title'); tt = text_of(t) if t is not None else ''
        p2 = path + [tt] if tt else path
        if any(SEC.search(x) for x in p2):
            for para in sec.findall('p'):
                for s in split_sent(text_of(para)):
                    if PAT.search(s):
                        out.append((' > '.join(p2), s))
        for sub in sec.findall('sec'):
            walk(sub, p2)
    for sec in body.findall('sec'):
        walk(sec, [])
    # 감사의 글 · 재료 표는 따로 — 감사의 글에 업체가 적히는 경우가 있음
    for ack in root.findall('.//ack'):
        for s in split_sent(text_of(ack)):
            if PAT.search(s):
                out.append(('Acknowledgements', s))
    return out, True

def main(xml_dir):
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(xml_dir, exist_ok=True)
    rows = list(csv.DictReader(open(S1, encoding='utf-8'), delimiter='\t'))
    with open(OUT_P, 'w', encoding='utf-8', newline='') as fp, open(OUT_S, 'w', encoding='utf-8', newline='') as fs:
        wp = csv.writer(fp, delimiter='\t'); ws = csv.writer(fs, delimiter='\t')
        wp.writerow(['study', '층', '같은 시험', 'bioproject_title', '고른 논문 pmid', 'pmcid', 'doi', 'year', 'paper_title', '제목 겹침', '고른 근거', '본문', '후보 문장 수', '다른 후보 수'])
        ws.writerow(['study', 'pmcid', '절', '시퀀싱 맥락', '문장'])
        for n, r in enumerate(rows, 1):
            hits = []
            for h in [x for x in r['epmc_hits'].split(' || ') if x.strip()]:
                p = h.split('|', 5)
                if len(p) == 6:
                    hits.append({'pmid': p[0], 'pmcid': p[1], 'doi': p[2], 'year': p[3], 'oa': p[4], 'title': p[5]})
            best = max(hits, key=lambda x: jacc(r['title'], x['title']), default=None)
            sim = jacc(r['title'], best['title']) if best else 0.0
            why = '제목 겹침 최대' + (' · 확인 필요(겹침 < 0.25)' if best and sim < 0.25 else '')
            if not best:
                why = 'Europe PMC 결과 없음' + (f" · NCBI pubmed {r['ncbi_pmids']}" if r['ncbi_pmids'] else '')
            body, nsent = '없음', 0
            if best and best['pmcid']:
                path = os.path.join(xml_dir, f"{best['pmcid']}.xml")
                try:
                    if not os.path.exists(path):
                        try:
                            x = get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={best['pmcid'].replace('PMC', '')}&rettype=xml")
                        except Exception:
                            x = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{best['pmcid']}/fullTextXML")
                        open(path, 'wb').write(x); time.sleep(0.4)
                    sents, ok = method_sentences(open(path, 'rb').read())
                    body = '있음' if ok else '본문 절 없음'
                    for sec, s in sents:
                        ws.writerow([r['study'], best['pmcid'], sec, '있음' if (CTX.search(s) or sec == 'Acknowledgements') else '', s])
                    nsent = len(sents)
                except Exception as e:
                    body = f'받기 실패({type(e).__name__})'
            elif best:
                body = 'PMC 없음(오픈 액세스 본문 아님)'
            wp.writerow([r['study'], r['층'], r['같은 시험'], r['title'], best['pmid'] if best else '', best['pmcid'] if best else '',
                         best['doi'] if best else '', best['year'] if best else '', best['title'] if best else '', f'{sim:.2f}', why, body, nsent,
                         max(0, len(hits) - 1)])
            fp.flush(); fs.flush()
            print(f"[{n}/{len(rows)}] {r['study']} · {body} · 후보 문장 {nsent} · 겹침 {sim:.2f}")

if __name__ == '__main__':
    main(sys.argv[1])
