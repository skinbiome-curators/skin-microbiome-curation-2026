"""s1 에서 번호로 논문을 못 찾은 연구를 BioProject 제목으로 Europe PMC 에서 다시 찾는다.

제목 낱말 겹침(Jaccard)이 0.5 이상인 결과만 s1 표의 epmc_hits 에 '제목검색' 표시를 붙여 더한다(그 밑은 버림 — 다른 논문일 수 있음).
결과는 s1 표를 덮어쓰기 전에 s1_논문찾기_261231_번호만.tsv 로 원본을 남긴다.
12/31 고침: 원본 표의 제목이 90자에서 잘려 있어 잘린 낱말까지 맞아야 하는 검색이 됐다(검토가 찾음 · PRJEB31199 를 놓침) → NCBI esummary 의
  잘리지 않은 project_title 로 찾고, 없으면 마지막 낱말을 버린다. 쓴 제목은 title_full 열에 남긴다.
실행: python -I s1b_제목으로_다시찾기.py
"""
import csv, json, os, re, shutil, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, 'results', '6_공개연구_외주집계')
S1 = os.path.join(RES, 's1_논문찾기_261231.tsv')
KEEP = os.path.join(RES, 's1_논문찾기_261231_번호만.tsv')
UA = {'User-Agent': 'skin-microbiome-study-tally/0.1'}

def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", (s or '').lower()) if len(w) > 2}

def jacc(a, b):
    A, B = words(a), words(b)
    return len(A & B) / len(A | B) if A and B else 0.0

def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            err = e; time.sleep(2 + 2 * k)
    raise err

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if not os.path.exists(KEEP):
        shutil.copy(S1, KEEP)
    rows = list(csv.DictReader(open(KEEP, encoding='utf-8'), delimiter='\t'))
    for r in rows:
        if int(r['epmc_n']) > 0:
            continue
        full = r['title']
        uid = (r.get('ncbi_bioproject_uid') or '').split(';')[0]
        if uid:  # 원본 표의 제목은 90자에서 잘려 있어(12/31 검토) NCBI 의 잘리지 않은 제목을 쓴다
            try:
                s = json.loads(get(f'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=bioproject&id={uid}&retmode=json'))
                full = s.get('result', {}).get(uid, {}).get('project_title') or full
                time.sleep(0.4)
            except Exception:
                pass
        if full == r['title'] and len(full) >= 90:
            full = full.rsplit(' ', 1)[0]  # 잘린 마지막 낱말을 버림
        r['title_full'] = full
        t = re.sub(r'[^A-Za-z0-9 ]', ' ', full)
        q = urllib.parse.quote(f'TITLE:({t})')
        d = json.loads(get(f'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=lite&pageSize=10'))
        keep = []
        for x in d.get('resultList', {}).get('result', []):
            s = jacc(full, x.get('title'))
            if s >= 0.5:
                keep.append(f"{x.get('pmid','')}|{x.get('pmcid','')}|{x.get('doi','')}|{x.get('pubYear','')}|oa={x.get('isOpenAccess','')}|{(x.get('title') or '')[:200]} [제목검색 {s:.2f}]")
        if keep:
            r['epmc_hits'] = ' || '.join(keep); r['epmc_n'] = str(len(keep))
        print(f"{r['study']} · 제목검색 {len(keep)}건")
        time.sleep(0.4)
    with open(S1, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r.keys())), delimiter='\t'); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main()
