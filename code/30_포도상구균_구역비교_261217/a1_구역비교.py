"""16S 증폭 부위(V3–V4 · V4)로 포도상구균 종이 갈리나 (2026-12-17).

NCBI RefSeq 16S 표적 유전자 모음(BioProject PRJNA33175)에서 종마다 기준 서열을 받아,
업계 프라이머로 잘라 낸 구간을 종끼리 견준다(차이 나는 염기 수).
- V3–V4: Illumina 16S 안내서 341F CCTACGGGNGGCWGCAG / 805R GACTACHVGGGTATCTAATCC
- V4: Earth Microbiome Project 515F GTGYCAGCMGCCGCGGTAA / 806R GGACTACNVGGGTWTCTAAT
한계: 종마다 기준 서열 1개(대개 기준 균주) — 한 유전체 안 16S 여러 벌의 차이 · 균주 차이는 못 봄.

실행: python a1_구역비교.py ../../results/5_포도상구균_구역비교   (인터넷 필요 · NCBI E-utilities)
"""
import itertools, json, os, re, sys, time, urllib.parse, urllib.request

SPECIES = ["Staphylococcus aureus", "Staphylococcus epidermidis", "Staphylococcus capitis",
           "Staphylococcus hominis", "Staphylococcus haemolyticus"]
IUPAC = {"A": "A", "C": "C", "G": "G", "T": "T", "R": "[AG]", "Y": "[CT]", "S": "[CG]", "W": "[AT]", "K": "[GT]",
         "M": "[AC]", "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]", "N": "[ACGT]"}
COMP = str.maketrans("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN")
REGIONS = {"V3-V4": ("CCTACGGGNGGCWGCAG", "GACTACHVGGGTATCTAATCC"),
           "V4": ("GTGYCAGCMGCCGCGGTAA", "GGACTACNVGGGTWTCTAAT")}
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8")

def fetch_16s(sp):
    term = f'"{sp}"[Organism] AND 33175[BioProject]'
    x = get(EU + "esearch.fcgi?" + urllib.parse.urlencode({"db": "nuccore", "term": term, "retmax": 5}))
    ids = re.findall(r"<Id>(\d+)</Id>", x)
    if not ids:
        return None
    time.sleep(0.4)
    fa = get(EU + "efetch.fcgi?" + urllib.parse.urlencode({"db": "nuccore", "id": ids[0], "rettype": "fasta", "retmode": "text"}))
    head, *seq = fa.strip().split("\n")
    return {"species": sp, "header": head[1:], "seq": "".join(seq).upper(), "n_hits": len(ids)}

def rx(p):
    return re.compile("".join(IUPAC[c] for c in p))

def amplicon(seq, fwd, rev):
    m1 = rx(fwd).search(seq)
    rc = rev.translate(COMP)[::-1]
    m2 = None
    for m in rx(rc).finditer(seq):
        m2 = m
    if not m1 or not m2 or m2.start() <= m1.end():
        return None
    return seq[m1.end():m2.start()]   # 프라이머를 뺀 사이 구간

def nw(a, b):
    """전역 정렬 편집 거리(치환 · 삽입 · 삭제 각 1)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb))
        prev = cur
    return prev[-1]

def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    refs = []
    for sp in SPECIES:
        r = fetch_16s(sp); time.sleep(0.4)
        if r:
            refs.append(r)
    with open(os.path.join(out_dir, "16S_기준서열_261217.fasta"), "w", encoding="utf-8") as f:
        for r in refs:
            f.write(f">{r['header']}\n{r['seq']}\n")
    res = {"refs": [{k: r[k] for k in ("species", "header", "n_hits")} | {"len": len(r["seq"])} for r in refs], "regions": {}}
    for name, (fw, rv) in list(REGIONS.items()) + [("전체 16S", (None, None))]:
        amps = {}
        for r in refs:
            amps[r["species"]] = r["seq"] if rv is None else amplicon(r["seq"], fw, rv)
        pairs = []
        for a, b in itertools.combinations([s for s in amps if amps[s]], 2):
            pairs.append({"a": a, "b": b, "len_a": len(amps[a]), "len_b": len(amps[b]), "차이_염기수": nw(amps[a], amps[b])})
        res["regions"][name] = {"구간_길이": {s: (len(v) if v else None) for s, v in amps.items()}, "쌍별": pairs}
    with open(os.path.join(out_dir, "포도상구균_구역비교_261217.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for r in res["refs"]:
        print(f"기준 서열: {r['header'][:90]} · {r['len']} bp")
    for name, v in res["regions"].items():
        print(f"\n[{name}] 구간 길이: " + ", ".join(f"{s.split()[1]} {l}" for s, l in v["구간_길이"].items()))
        for p in v["쌍별"]:
            print(f"   {p['a'].split()[1]:12s} vs {p['b'].split()[1]:12s} 차이 {p['차이_염기수']}")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
