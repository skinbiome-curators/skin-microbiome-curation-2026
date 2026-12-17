"""07 의 0주 6속이 시약 오염 신호(심도와 음의 상관)를 보이나 (2026-12-17).

방법은 옛 주제 코드 6(`../6_오염점검.py`)과 같다:
상대비율과 시퀀싱 심도(read_depth_final)의 스피어만 상관 · 검출률 50 % 이상 속만 · BH 보정 ·
rho <= -0.30 이고 q < 0.05 이면 '오염 의심'. 오염을 확정하는 검사가 아니라 의심 신호를 찾는 검사다.

07 은 시점 = 런이라(0W 런 242 · 4W 런 243 …) 전체 시료로 상관을 보면 런 차이가 섞인다.
그래서 **시점(= 런) 안에서 따로** 본다. 전체 결과는 참고로만 남긴다.

실행: python a1_런안_오염점검.py ../../data ../../results/1_07_효능시험_점검
"""
import json, os, sys
import pandas as pd
from scipy.stats import spearmanr

RHO_CUT, DET_MIN = -0.30, 50.0
SIX = ["Acetobacter", "Akkermansia", "Bacteroides", "Lachnospiraceae NK4A136 group", "Sphingomonas", "Wolbachia"]

def bh(ps):
    n = len(ps); order = sorted(range(n), key=lambda i: ps[i]); q = [0] * n; prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, ps[i] * n / rank); q[i] = prev
    return q

def scan(sub, cnt, name):
    depth = sub["read_depth_final"].astype(float).values
    tot = cnt.loc[sub.index, "total_reads"].astype(float)
    rel = cnt.loc[sub.index].drop(columns=["total_reads"]).div(tot, axis=0)
    rows = []
    for g in rel.columns:
        if g in ("Unassigned", "unidentified", "metagenome"):
            continue
        v = rel[g].values
        det = 100 * (v > 0).mean()
        if det < DET_MIN:
            continue
        r, p = spearmanr(depth, v)
        if pd.isna(r):
            continue
        rows.append({"genus": g, "detect_pct": round(det, 1), "median_pct": round(100 * float(pd.Series(v).median()), 3),
                     "rho_depth": round(float(r), 3), "p": float(p)})
    for r, q in zip(rows, bh([x["p"] for x in rows])):
        r["q_bh"] = round(q, 4)
    suspect = sorted([r for r in rows if r["rho_depth"] <= RHO_CUT and r["q_bh"] < 0.05], key=lambda r: r["rho_depth"])
    six = {r["genus"]: r for r in rows if r["genus"] in SIX}
    return {"n": int(len(sub)), "depth_median": float(pd.Series(depth).median()), "n_genus_screened": len(rows),
            "suspect": suspect, "six": six, "six_not_screened": [g for g in SIX if g not in six]}

def main(data, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cnt = pd.read_csv(os.path.join(data, "07_skincare_16S_genus_count.tsv"), sep="\t", index_col="run")
    info = pd.read_csv(os.path.join(data, "07_skincare_16S_sample_info.tsv"), sep="\t", index_col="run")
    info = info.loc[info.index.intersection(cnt.index)]
    res = {"method": "코드 6 과 같은 심도-상관(스피어만 · 검출률 50 % 이상 · BH · rho<=-0.30 & q<0.05)",
           "region": sorted(info["region"].dropna().unique().tolist()), "by_timepoint": {}}
    for tp, sub in info.groupby("timepoint"):
        res["by_timepoint"][tp] = scan(sub, cnt, tp)
    res["all_samples_confounded"] = scan(info, cnt, "all")
    with open(os.path.join(out_dir, "런안_오염점검_261217.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k, v in list(res["by_timepoint"].items()) + [("전체(런 섞임 · 참고)", res["all_samples_confounded"])]:
        print(f"\n[{k}] n={v['n']} 심도 중앙 {v['depth_median']:.0f} · 검사한 속 {v['n_genus_screened']} · 의심 {len(v['suspect'])}")
        for r in v["suspect"][:10]:
            print(f"   의심 {r['genus']:32s} 검출 {r['detect_pct']:5.1f}% 중앙 {r['median_pct']:7.3f}% rho {r['rho_depth']:+.3f} q {r['q_bh']:.4f}")
        for g in SIX:
            r = v["six"].get(g)
            print(f"   6속 {g:32s} " + (f"rho {r['rho_depth']:+.3f} q {r['q_bh']:.4f} 검출 {r['detect_pct']:.0f}% 중앙 {r['median_pct']:.3f}%" if r else "검출률 50 % 미만 — 검사 안 함"))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], sys.argv[2])
