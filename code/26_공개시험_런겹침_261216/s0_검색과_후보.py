# -*- coding: utf-8 -*-
"""s0 — ENA 에서 피부 마이크로바이옴 연구를 찾고, 낱말로 거른 뒤 층을 판정한다 (2026-12-16).

검색식(ENA portal · result=study · 제목):
  (study_title="*skin*" OR "*cutaneous*" OR "*facial*" OR "*derm*") AND
  (study_title="*microbi*" OR "*16S*" OR "*bacteri*" OR "*fung*")
  ※ 처음 쓴 '*microbio*' 는 'microbial' 을 놓쳐 07 이 빠졌다 → '*microbi*' 로 고침.
낱말 거르기: 개입 · 시간 낱말(INC)이 있고, 동물 · 식물 등(EXC)이 없는 제목만.
층(제목을 한 줄씩 읽고 판정 · 이유는 표의 마지막 칸):
  가 = 화장품 · 스킨케어 · 비의약 국소 제품 개입 / 나 = 의학적 치료 · 질병 종단 / 다 = 기타 노출 개입 / 라 = 개입 없는 종단 관찰 / 제외

실행: python s0_검색과_후보.py            (저장된 검색 결과로 다시 거름)
      python s0_검색과_후보.py --download (ENA 에서 다시 검색 — 결과가 그날의 ENA 에 따라 달라질 수 있음)
출력: results/2_공개시험_런겹침/공개시험_런겹침_후보판정_261216.tsv
"""
import csv, re, sys, urllib.parse, urllib.request
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data' / '공개시험_런겹침_261216'
RES = ROOT / 'results' / '2_공개시험_런겹침'   # 2026-12-17 분류 폴더
SEARCH = DATA / 'ena_skin_studies_v2.tsv'
OUT = RES / '공개시험_런겹침_후보판정_261216.tsv'

QUERY = ('(study_title="*skin*" OR study_title="*cutaneous*" OR study_title="*facial*" OR study_title="*derm*") AND '
         '(study_title="*microbi*" OR study_title="*16S*" OR study_title="*bacteri*" OR study_title="*fung*")')
INC = (r'cosmetic|skin ?care|moisturi|cream|lotion|emollient|cleans|sunscreen|topical|probiotic|prebiotic|postbiotic|treatment|treated|'
       r'intervention|trial|product|formulation|serum|wash|soap|shampoo|longitudinal|time ?course|time ?series|before and after|'
       r'follow-up|baseline|week|daily|application|applied|use of|therapy')
EXC = (r'amphibian|frog|fish|mouse|mice|murine|\brat\b|\brats\b|dog|canine|\bcat\b|feline|pig|porcine|swine|\bbat\b|salamander|newt|toad|'
       r'coral|plant|cattle|\bcow|bovine|horse|equine|chicken|poultry|elegans|zebrafish|shark|whale|dolphin|snake|lizard|reptile|bird|'
       r'insect|\bbee\b|sponge|\bseal\b|primate|macaque|animal|piglet|tadpole|\beel|turtle|axolotl|hydra|salmon|trout|seabass|dugong|'
       r'pork|teat|calves|calf|tilapia|carp|shrimp|leaf|root|soil')

G = {'PRJEB44885', 'PRJNA1514939', 'PRJNA1559233', 'PRJEB22907', 'PRJEB27311', 'PRJEB28732', 'PRJNA1015385', 'PRJNA1126159',
     'PRJNA1219318', 'PRJNA1271780', 'PRJNA495639', 'PRJNA640303', 'PRJNA757535', 'PRJNA759361', 'PRJNA757525', 'PRJNA902366'}
N = {'PRJDB18292', 'PRJDB43342', 'PRJDB43349', 'PRJEB31199', 'PRJEB41628', 'PRJEB41859', 'PRJEB66184', 'PRJEB66726', 'PRJEB75532',
     'PRJEB75533', 'PRJNA1014787', 'PRJNA1225120', 'PRJNA1295847', 'PRJNA1492052', 'PRJNA1521571', 'PRJNA559803', 'PRJNA635382',
     'PRJNA724864', 'PRJNA780694', 'PRJNA837426', 'PRJEB17696', 'PRJEB46105', 'PRJNA1285305', 'PRJNA383404', 'PRJNA395539',
     'PRJNA427318', 'PRJNA759575', 'PRJNA853302', 'PRJEB13307', 'PRJNA893828', 'PRJEB27442', 'PRJNA1497343', 'PRJNA1567302',
     'PRJNA390784', 'PRJNA810339', 'PRJNA1378165', 'PRJNA593988', 'PRJNA488995', 'PRJNA489001', 'PRJNA1144678'}
D = {'PRJNA688574', 'PRJEB20777', 'PRJNA377414'}
L = {'PRJDB16177', 'PRJNA788575', 'PRJNA1034158'}
WHY_EX = {'PRJNA1461349': '동물(듀공)', 'PRJNA1570517': '식품(돼지고기)', 'PRJNA549513': '세균 배양 모음', 'PRJDB46036': '동물(송어)',
          'PRJDB6685': '동물 모델(제목상 · 확인 전)', 'PRJEB63336': '동물(젖소 유두)', 'PRJEB96918': '동물(송아지)', 'PRJNA1553345': '세균 유전체',
          'PRJNA553551': '단면 관찰(개입 · 시점 없음 · wash=Washington)', 'PRJNA565540': '동물(연어)', 'PRJNA741392': '동물(농어)',
          'PRJNA932468': '동물 모델(제목상)', 'PRJNA1054551': '동물 모델(제목상)', 'PRJNA1136551': '동물 모델(제목상)', 'PRJNA1123227': '식물',
          'PRJNA20587': '곰팡이 유전체', 'PRJNA1007684': '식물', 'PRJNA1060682': '식물', 'PRJNA1517734': '장(腸)만', 'PRJNA1561850': '식물',
          'PRJNA487137': '동물(햄스터) · 장', 'PRJNA658364': '동물(양)', 'PRJNA699431': '장(腸)만', 'PRJNA902945': '법과학 · 단면',
          'PRJNA910666': '감염 조직 치료 실험(제목상 · 동물 추정)', 'PRJNA948059': '장(腸)만', 'PRJNA1060341': '장(腸)만', 'PRJNA12827': '곰팡이 유전체',
          'PRJNA439447': '장(腸)만', 'PRJEB8095': '곰팡이 유전체', 'PRJNA143547': '곰팡이 발현', 'PRJNA530257': '세포 실험', 'PRJNA530247': '세포 실험',
          'PRJNA796789': '세포 · 동물 기전(제목상)', 'PRJNA1369741': '치료 전 단면(제목상)'}


def download():
    url = 'https://www.ebi.ac.uk/ena/portal/api/search?' + urllib.parse.urlencode({
        'result': 'study', 'query': QUERY, 'fields': 'study_accession,secondary_study_accession,study_title,first_public',
        'limit': 0, 'format': 'tsv'})
    SEARCH.write_bytes(urllib.request.urlopen(url, timeout=120).read())


def main():
    if '--download' in sys.argv or not SEARCH.exists():
        download()
    rows = list(csv.DictReader(open(SEARCH, encoding='utf-8'), delimiter='\t'))
    keep = [r for r in rows if re.search(INC, r['study_title'], re.I) and not re.search(EXC, r['study_title'], re.I)]
    out = []
    for r in keep:
        a = r['study_accession']
        if a in G: s, why = '가', '화장품 · 스킨케어 · 비의약 국소 제품'
        elif a in N: s, why = '나', '의학적 치료 · 질병 종단'
        elif a in D: s, why = '다', '기타 노출 개입'
        elif a in L: s, why = '라', '개입 없는 종단 관찰'
        else: s, why = '제외', WHY_EX.get(a, '??')
        out.append({**r, '층': s, '판정 이유(제목 기준)': why})
    unknown = [o['study_accession'] for o in out if o['판정 이유(제목 기준)'] == '??']
    if unknown:
        raise SystemExit(f'판정 안 된 연구(새로 잡힘 — 제목을 읽고 층을 정할 것): {unknown}')
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter='\t')
        w.writeheader(); w.writerows(out)
    from collections import Counter
    print('검색', len(rows), '→ 낱말 거름', len(keep), '·', dict(Counter(o['층'] for o in out)))


if __name__ == '__main__':
    main()
