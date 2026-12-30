"""공개 피부 연구 48건(results/2_공개시험_런겹침/공개시험_런겹침_판정_261216.tsv)의 BioProject 번호로 논문을 찾는다.

- Europe PMC 검색: 번호를 따옴표로 묶어 본문 · 서지에서 찾음(오픈 액세스 본문이 있으면 잡힘)
- NCBI: bioproject 번호 → elink 로 pubmed 연결
결과: results/6_공개연구_외주집계/s1_논문찾기_261231.tsv (중간에 끊겨도 다시 돌리면 이미 찾은 번호는 건너뜀)
실행: python -I s1_논문찾기.py
"""
import csv, json, os, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'results', '2_공개시험_런겹침', '공개시험_런겹침_판정_261216.tsv')
OUT = os.path.join(ROOT, 'results', '6_공개연구_외주집계', 's1_논문찾기_261231.tsv')
UA = {'User-Agent': 'skin-microbiome-study-tally/0.1'}

def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            time.sleep(2 + 2 * k); err = e
    raise err

def epmc(acc):
    q = urllib.parse.quote(f'"{acc}"')
    d = json.loads(get(f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=lite&pageSize=25'))
    out = []
    for x in d.get('resultList', {}).get('result', []):
        out.append({'pmid': x.get('pmid', ''), 'pmcid': x.get('pmcid', ''), 'doi': x.get('doi', ''),
                    'title': (x.get('title') or '')[:200], 'year': x.get('pubYear', ''), 'src': x.get('source', ''),
                    'oa': x.get('isOpenAccess', ''), 'inpmc': x.get('inPMC', '')})
    return out

def ncbi(acc):
    e = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
    d = json.loads(get(e + 'esearch.fcgi?db=bioproject&term=' + urllib.parse.quote(f'{acc}[Project Accession]') + '&retmode=json'))
    ids = d.get('esearchresult', {}).get('idlist', [])
    time.sleep(0.4)
    pm = []
    for i in ids:
        l = json.loads(get(e + f'elink.fcgi?dbfrom=bioproject&db=pubmed&id={i}&retmode=json'))
        for ls in l.get('linksets', []):
            for db in ls.get('linksetdbs', []):
                pm += db.get('links', [])
        time.sleep(0.4)
    return ids, sorted(set(pm))

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    rows = list(csv.DictReader(open(SRC, encoding='utf-8'), delimiter='\t'))
    done = set()
    if os.path.exists(OUT):
        done = {r['study'] for r in csv.DictReader(open(OUT, encoding='utf-8'), delimiter='\t')}
    new = not os.path.exists(OUT)
    with open(OUT, 'a', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        if new:
            w.writerow(['study', '층', '같은 시험', 'title', 'epmc_n', 'epmc_hits', 'ncbi_bioproject_uid', 'ncbi_pmids', 'fetched_on'])
        for n, r in enumerate(rows, 1):
            acc = r['study']
            if acc in done:
                continue
            try:
                h = epmc(acc); time.sleep(0.3)
                uid, pm = ncbi(acc)
                hits = ' || '.join(f"{x['pmid']}|{x['pmcid']}|{x['doi']}|{x['year']}|oa={x['oa']}|{x['title']}" for x in h)
                w.writerow([acc, r['층'], r['같은 시험'], r['title'], len(h), hits, ';'.join(uid), ';'.join(pm), time.strftime('%Y-%m-%d')])
                f.flush()
                print(f'[{n}/{len(rows)}] {acc} · Europe PMC {len(h)} · NCBI pubmed {len(pm)}')
            except Exception as e:
                print(f'[{n}/{len(rows)}] {acc} 실패: {type(e).__name__} {e}')

if __name__ == '__main__':
    main()
