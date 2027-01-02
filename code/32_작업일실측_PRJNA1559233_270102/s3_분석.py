#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
32 · s3 — PRJNA1559233 군집 분석 · PERMANOVA · 핵심 균 비율 · 런에 몰린 속 (2027-01-02 · 작업일 실측 5–6단계)

입력(results/7_작업일실측_PRJNA1559233/): 속수준_리드수.tsv(s2) · dada2_거르기.tsv(s2) · 시료별_런기록.tsv(s1)
방법 — 코드 25(07 견본)와 같은 함수를 가져다 쓴다(bray_curtis · clr · euclid · gower · two_factor · pcoa · ss_groups)
  ① 전체 93개: 거리 ~ 참여자(31) + 시점(3) · 균형 설계 · 시점 p 는 참여자 안에서 시점 라벨 섞음(9,999번)
  ② 세 시점 모두 같은 플로셀(FL100001502 만)에서 읽힌 참여자(s1 결과 11명)만: 같은 모형 — 런이 같을 때의 시점 설명력
  ③ D28 31개 안: FL100001502 만 ↔ 다른 플로셀(조합) · 한 요인 · 라벨 섞음(9,999번) — 같은 시점 안의 런 차이
     (그 사람들의 개인 차이가 섞인다 — 참여자가 다르므로)
  ④ 런에 몰린 속: 코드 24 규칙(1 % 문턱 · 한 묶음 시료의 80 % 이상에서 검출 · 다른 묶음은 20 % 이하)을 플로셀 묶음에 적용
  ⑤ 핵심 균 비율: Cutibacterium · Staphylococcus · Lactobacillus 시점별 평균 상대비율(시료별 비율의 산술평균) — 전체 · ② 의 참여자
     Lactobacillus 는 제품 성분 이름(발효 여과물)이라 적을 뿐 해석하지 않는다.
출력: s3_결과.json · 핵심균_비율.tsv · pcoa_좌표.tsv · 그림1_리드수.{png,svg} · 그림2_PCoA.{png,svg}
"""
import importlib.util, json, os, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.environ.get('S32_OUT') or os.path.join(ROOT, 'results', '7_작업일실측_PRJNA1559233')   # S32_OUT = 시험용 폴더
spec = importlib.util.spec_from_file_location('c25', os.path.join(ROOT, 'code', '25_런효과_PERMANOVA_261209.py'))
c25 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c25)
TPS = ['D0', 'D14', 'D28']; MAIN_FC = 'FL100001502'; P = 9999; SEED = 20270102
CORE = ['Cutibacterium', 'Staphylococcus', 'Lactobacillus']
COL = {'D0': '#257de0', 'D14': '#f47230', 'D28': '#00b894'}
plt.rcParams['font.family'] = ['Malgun Gothic', 'DejaVu Sans']


def one_factor_perm(G, lab, rng, P=P):
    sst = np.trace(G); n = G.shape[0]; k = lab.max() + 1
    obs = c25.ss_groups(G, lab)[0]
    df_a, df_r = k - 1, n - k
    F = (obs / df_a) / ((sst - obs) / df_r)
    perms = np.array([rng.permutation(lab) for _ in range(P)])
    ssp = c25.ss_groups(G, perms)
    Fp = (ssp / df_a) / ((sst - ssp) / df_r)
    return {'n': int(n), 'F': float(F), 'R2': float(obs / sst), 'p': float((np.sum(Fp >= F - 1e-12) + 1) / (P + 1))}


def tidy(res):
    return {k: (round(float(v), 6) if isinstance(v, (float, np.floating)) else v) for k, v in res.items()}


def main():
    rng = np.random.default_rng(SEED)
    cnt = pd.read_csv(os.path.join(OUT, '속수준_리드수.tsv'), sep='\t', index_col=0)
    meta = pd.read_csv(os.path.join(OUT, '시료별_런기록.tsv'), sep='\t', index_col='ENA_런')
    trk = pd.read_csv(os.path.join(OUT, 'dada2_거르기.tsv'), sep='\t', index_col=0)
    meta = meta.loc[cnt.index]
    meta['tp_i'] = meta['시점'].map({t: i for i, t in enumerate(TPS)})
    meta = meta.sort_values(['참여자', 'tp_i']); cnt = cnt.loc[meta.index]
    chk = meta.groupby('참여자')['시점'].apply(list)
    assert all(v == TPS for v in chk), '참여자마다 세 시점이 하나씩이 아니다'
    subj = pd.factorize(meta['참여자'])[0]; tp = meta['tp_i'].values
    rel = cnt.div(cnt.sum(axis=1), axis=0)
    res = {'시료': int(len(cnt)), '참여자': int(len(chk)), '속': int(cnt.shape[1]),
           '리드_거른뒤_키메라뒤': {t: dict(평균=float(trk.loc[meta.index[meta['시점'] == t], '키메라뒤'].mean()),
                                  최소=int(trk.loc[meta.index[meta['시점'] == t], '키메라뒤'].min()),
                                  최대=int(trk.loc[meta.index[meta['시점'] == t], '키메라뒤'].max()),
                                  합=int(trk.loc[meta.index[meta['시점'] == t], '키메라뒤'].sum())) for t in TPS}}
    G_bc = c25.gower(c25.bray_curtis(cnt)); G_ait = c25.gower(c25.euclid(c25.clr(cnt)))
    res['①_전체'] = {nm: {k: tidy(v) if isinstance(v, dict) else v for k, v in c25.two_factor(G, subj, tp, rng, P).items()}
                    for nm, G in [('BC', G_bc), ('Aitchison', G_ait)]}
    # ② 세 시점 모두 FL100001502 만인 참여자
    same = [s for s, g in meta.groupby('참여자') if (g['조합'] == MAIN_FC).all()]
    m2 = meta[meta['참여자'].isin(same)]; c2 = cnt.loc[m2.index]
    s2 = pd.factorize(m2['참여자'])[0]; t2 = m2['tp_i'].values
    res['②_같은플로셀_참여자'] = {'참여자': same, 'n': len(same)}
    for nm, G in [('BC', c25.gower(c25.bray_curtis(c2))), ('Aitchison', c25.gower(c25.euclid(c25.clr(c2))))]:
        r = c25.two_factor(G, s2, t2, rng, P)
        res['②_같은플로셀_참여자'][nm] = {k: tidy(v) if isinstance(v, dict) else v for k, v in r.items()}
    # ③ D28 안에서 플로셀 차이
    m3 = meta[meta['시점'] == 'D28']; c3 = cnt.loc[m3.index]
    lab3 = (m3['조합'] != MAIN_FC).astype(int).values
    res['③_D28_플로셀'] = {'FL100001502만': int((lab3 == 0).sum()), '다른플로셀': int((lab3 == 1).sum())}
    for nm, G in [('BC', c25.gower(c25.bray_curtis(c3))), ('Aitchison', c25.gower(c25.euclid(c25.clr(c3))))]:
        res['③_D28_플로셀'][nm] = one_factor_perm(G, lab3, rng)
    # ④ 런(플로셀 묶음)에 몰린 속 — 묶음 = FL100001502 만 / 그 밖
    grp = np.where(meta['조합'] == MAIN_FC, 'FL100001502만', '다른플로셀')
    det = (rel >= 0.01)
    flagged = []
    for g in ['FL100001502만', '다른플로셀']:
        inn, outg = det[grp == g].mean(), det[grp != g].mean()
        for genus in rel.columns[(inn >= 0.8) & (outg <= 0.2)]:
            flagged.append({'속': genus, '몰린_묶음': g, '묶음안_검출': round(float(inn[genus]), 3), '묶음밖_검출': round(float(outg[genus]), 3)})
    res['④_런에_몰린_속'] = flagged
    # ⑤ 핵심 균
    rows = []
    for genus in CORE:
        v = rel[genus] if genus in rel.columns else pd.Series(0.0, index=rel.index)
        for who, idx in [('전체', meta.index), (f'같은 플로셀 참여자 {len(same)}명', m2.index)]:
            mm = meta.loc[idx]
            mu = {t: float(v.loc[mm.index[mm['시점'] == t]].mean() * 100) for t in TPS}
            rows.append({'속': genus, '범위': who, **{t: round(mu[t], 2) for t in TPS}, '차_28일_사용전': round(mu['D28'] - mu['D0'], 2)})
    pd.DataFrame(rows).to_csv(os.path.join(OUT, '핵심균_비율.tsv'), sep='\t', index=False)
    res['⑤_핵심균_비율_퍼센트'] = rows
    res['상위10속_전체평균_퍼센트'] = {k: round(float(v) * 100, 2) for k, v in rel.mean().sort_values(ascending=False).head(10).items()}
    # 그림 1 — 시료별 리드 수(거른 뒤 · 키메라 뒤)
    fig, ax = plt.subplots(figsize=(7.4, 1.75), dpi=220)
    for i, t in enumerate(TPS):
        y = trk.loc[meta.index[meta['시점'] == t], '키메라뒤'].values
        ax.scatter(y, np.full(len(y), i) + rng.uniform(-0.18, 0.18, len(y)), s=14, color=COL[t], alpha=.85, lw=0)
        ax.plot([np.median(y)] * 2, [i - .3, i + .3], color='#191919', lw=1.6)
    ax.set_yticks(range(3)); ax.set_yticklabels(['D0 (사용 전)', 'D14 (14일)', 'D28 (28일)'], fontsize=7); ax.invert_yaxis(); ax.tick_params(labelsize=7)
    ax.set_xlabel('시료당 리드 수 (거른 뒤 · 키메라 제거 뒤)', fontsize=7); ax.grid(axis='x', color='#e6e6e6'); ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); [fig.savefig(os.path.join(OUT, f'그림1_리드수.{e}')) for e in ('png', 'svg')]; plt.close(fig)
    # 그림 2 — PCoA(BC) · 색 = 시점 · 속 빈 점 = FL100001502 가 아닌 플로셀
    co, ev = c25.pcoa(G_bc)
    pd.DataFrame({'ENA_런': meta.index, '시점': meta['시점'], '조합': meta['조합'], 'PC1': co[:, 0], 'PC2': co[:, 1]}).to_csv(
        os.path.join(OUT, 'pcoa_좌표.tsv'), sep='\t', index=False)
    fig, ax = plt.subplots(figsize=(4.2, 3.1), dpi=220)
    for t in TPS:
        for main_fc, face in [(True, None), (False, 'none')]:
            k = (meta['시점'].values == t) & ((meta['조합'].values == MAIN_FC) == main_fc)
            ax.scatter(co[k, 0], co[k, 1], s=22, edgecolors=COL[t], facecolors=COL[t] if face is None else 'none', lw=1.1,
                       label=f"{t} · {'플로셀 A 만' if main_fc else '그 밖'}")
    ax.set_xlabel(f'PC1 ({ev[0]*100:.1f}%)'); ax.set_ylabel(f'PC2 ({ev[1]*100:.1f}%)')
    ax.legend(fontsize=5.8, frameon=False, loc='best'); ax.tick_params(labelsize=6.5); ax.xaxis.label.set_size(7); ax.yaxis.label.set_size(7); ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout(); [fig.savefig(os.path.join(OUT, f'그림2_PCoA.{e}')) for e in ('png', 'svg')]; plt.close(fig)
    res['PCoA_설명'] = [round(float(x) * 100, 1) for x in ev]
    json.dump(res, open(os.path.join(OUT, 's3_결과.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)
    print(json.dumps({k: res[k] for k in ['①_전체', '②_같은플로셀_참여자', '③_D28_플로셀', '④_런에_몰린_속', '⑤_핵심균_비율_퍼센트']},
                     ensure_ascii=False, indent=1, default=float)[:6000])


if __name__ == '__main__':
    main()
