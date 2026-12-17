"""마이크로바이옴 논문 철회를 사유별로 센다 (2026-12-17).

물음: 출판사가 마이크로바이옴 논문에서 실제로 본 손해(철회)는 사기형인가, 자료 · 분석의 질 때문인가?

입력: Crossref 공개 Retraction Watch 자료 `retraction_watch.csv`
      (https://gitlab.com/crossref/retraction-watch-data — 저장소에 넣지 않음 · 약 69 MB)
출력: <결과 폴더>/마이크로바이옴_철회_261217.csv (제목으로 뽑은 줄 전체)
      <결과 폴더>/마이크로바이옴_철회_요약_261217.json (세기 결과)

실행: python a1_철회_세기.py <retraction_watch.csv> <results/4_마이크로바이옴_철회>
"""
import collections
import json
import os
import re
import sys

import pandas as pd

TITLE = re.compile(r"microbiom|microbiota|16S rRNA|16S rDNA|metagenom|mycobiom|virome", re.I)
# Retraction Watch 사유 분류에서 '자료 · 분석의 질' 쪽 낱말
QUALITY = re.compile(
    r"Error in Data|Error in Analyses|Error in Results|Contamination|Results Not Reproducible|"
    r"Unreliable Data|Unreliable Results|Concerns/Issues About Data|Error in Materials|Error in Methods", re.I)
# 사기 · 부정 쪽 낱말(논문 공장 · 조작 · 표절 · 심사 조작 · 컴퓨터 생성 등)
FRAUD = re.compile(
    r"Paper Mill|Fabrication|Falsification|Manipulation|Duplication|Plagiarism|Fake Peer Review|Peer Review|"
    r"Randomly Generated|Computer-Aided|Computer-Generated|Rogue Editor|Misconduct|Citation", re.I)
SKIN = re.compile(r"skin|cutaneous|dermat|acne|eczema|psoria", re.I)


def reasons(s):
    return [x.strip().lstrip("+") for x in s.split(";") if x.strip()]


def main(src, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    df = pd.read_csv(src, dtype=str, encoding="utf-8").fillna("")
    latest = pd.to_datetime(df["RetractionDate"], errors="coerce", format="%m/%d/%Y %H:%M").max()
    m = df[df["Title"].str.contains(TITLE)].copy()
    r = m[m["RetractionNature"] == "Retraction"].copy()
    r["year"] = r["RetractionDate"].str.extract(r"/(\d{4})")[0]
    r["q"] = r["Reason"].str.contains(QUALITY)
    r["f"] = r["Reason"].str.contains(FRAUD)
    cnt = collections.Counter(x for s in r["Reason"] for x in reasons(s))
    q_only = r[r["q"] & ~r["f"]].sort_values("RetractionDate")
    skin = m[m["Title"].str.contains(SKIN)]
    summary = {
        "원자료_줄수": int(len(df)),
        "원자료_가장늦은_철회일": str(latest.date()) if pd.notna(latest) else "",
        "제목_마이크로바이옴_줄수": int(len(m)),
        "종류별": m["RetractionNature"].value_counts().to_dict(),
        "철회_연도별": r["year"].value_counts().sort_index().to_dict(),
        "철회_사유_상위30": dict(cnt.most_common(30)),
        "철회_사기형사유_있음": int(r["f"].sum()),
        "철회_질사유_있음": int(r["q"].sum()),
        "철회_질사유만_사기형없음": int((r["q"] & ~r["f"]).sum()),
        "철회_둘다없음": int((~r["q"] & ~r["f"]).sum()),
        "질사유만_목록": q_only[["RetractionDate", "Journal", "Publisher", "Title", "Reason"]].to_dict("records"),
        "피부낱말_줄": skin[["RetractionNature", "RetractionDate", "Journal", "Title", "Reason"]].to_dict("records"),
    }
    m.to_csv(os.path.join(out_dir, "마이크로바이옴_철회_261217.csv"), index=False, encoding="utf-8-sig")
    with open(os.path.join(out_dir, "마이크로바이옴_철회_요약_261217.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if not k.endswith("목록") and not k.endswith("줄")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], sys.argv[2])
