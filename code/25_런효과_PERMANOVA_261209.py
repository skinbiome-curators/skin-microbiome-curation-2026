#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
25 07 화장품 시험 — 시퀀싱 런(= 시점)이 군집을 얼마나 설명하나  (2026-12-09 작성)

왜: 연구원 A 후속 답(근거장부 E89 · E90 · E91).
  - E90 「일반적으로는 CLR이나 Bray-Curtis 변환 후 PCA/PCoA와 PERMANOVA로 런에 따른 군집과
    설명력(R^2 또는 omega 제곱값, permutation p값)을 확인해 볼 수는 있습니다」 → 그 방법을 07 에 그대로 쓴다.
  - E89 「0주와 4주가 각각 한 런에 완전히 분리되어 있으면 batch effect를 분리하기 어렵습니다」 ·
    「22:3으로 불균형하게 구성되어 있어서 batch effect를 확인하기는 어려울 것」
  → 이 분석이 답할 수 있는 것은 '시점과 런이 **함께** 군집을 얼마나 설명하나'와 '그 크기가 사람 사이 차이에 비해
    어느 정도인가'까지다. 시점 효과와 런 효과를 **나누지는 못한다**(0주 = 런 242 · 4주 = 런 243).

입력
  data/07_skincare_16S_genus_count.tsv    시료 × 속 원시 리드 수(행 합 = read_depth_final)
  data/07_skincare_16S_sample_info.tsv    subject · timepoint
  results/1_07_효능시험_점검/효능판정_시범_런번호.tsv          FASTQ 머리줄에서 읽은 MiSeq 런 번호(코드 24)

거리 다섯 가지
  BC        Bray-Curtis — 상대 풍부도(리드 수 ÷ 행 합)
  Ait       Aitchison — CLR(리드 수 + 1) 의 유클리드 거리 = CLR 위의 PCA
  Ait_p10   Aitchison — 시료 10% 이상(8개 이상)에서 검출된 속만(0 이 많은 속의 영향을 보는 민감도 확인)
  BC_no6 · Ait_no6   0W 에 몰린 6속을 뺀 뒤 같은 계산(BC 는 남은 속으로 비율을 다시 냄)
    6속 = 코드 24 규칙(1 % 문턱 · 한 시점 시료의 80 % 이상에서 검출 · 다른 시점은 20 % 이하)으로 찾은 속:
    Acetobacter · Akkermansia · Bacteroides · Lachnospiraceae NK4A136 group · Sphingomonas · Wolbachia.
    주의: 0W 에 몰렸다는 이유로 고른 속이라, 빼면 0W 차이가 어느 정도 줄어드는 것은 고른 방식 때문이다.
    볼 것은 '빼고도 0W 가 따로 떨어지나'다.

검정
  ① 전체 75개: 거리 ~ 피험자(25) + 시점(3). 균형 설계(25명 모두 3시점)라 두 항의 SS 는 순서와 무관.
     시점 p: 피험자 안에서 시점 라벨을 섞는다(반복 측정). 피험자 p: 시점 안에서 피험자 라벨을 섞는다.
  ② 시점 두 개씩(0W–4W · 0W–2W · 2W–4W): 같은 모형 · 피험자 안에서 섞음. 0W–4W 는 런 242 ↔ 243 이 통째로 갈린다.
  ③ 2주 25개 안: 런 241(22) ↔ 244(3) · 한 요인 · 3개를 고르는 2,300 가지를 모두 세는 정확 검정.
     2주에는 한 사람에 시료 하나라 런 차이와 그 3명의 개인 차이가 섞인다.
  효과 크기: R² = SS_효과 / SS_전체 · ω² = (SS_효과 − df_효과 · MS_잔차) / (SS_전체 + MS_잔차).
  퍼짐(참고): 시점마다 중심까지 거리의 평균 — PERMANOVA 는 퍼짐 차이에도 반응하므로 함께 적는다(검정은 하지 않음).

출력
  results/1_07_효능시험_점검/런효과_PERMANOVA_261209.json · .tsv(검정 표) · _좌표.tsv(그림 자료) · _그림.{png,pdf}
"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data')
TAB = os.path.join(ROOT, 'results', '1_07_효능시험_점검')   # 2026-12-17 분류 폴더
OUT = os.path.join(TAB, '런효과_PERMANOVA_261209')

N_PERM = 9999
SEED = 20261209
PREV_MIN = 0.10
TPS = ['0W', '2W', '4W']
SIX = ['Acetobacter', 'Akkermansia', 'Bacteroides', 'Lachnospiraceae NK4A136 group', 'Sphingomonas', 'Wolbachia']

# 그림 색 — 범주형 3색(밝은 바탕 검사 통과 · 대비 경고 → 모양 · 범례로 보완)
COL = {'0W': '#257de0', '2W': '#f47230', '4W': '#00b894'}
MARK = {'0W': 'o', '2W': 's', '4W': '^'}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'


# ── 읽기 ─────────────────────────────────────────────────────────────────────
def load():
    cnt = pd.read_csv(os.path.join(RAW, '07_skincare_16S_genus_count.tsv'), sep='\t', index_col=0)
    si = pd.read_csv(os.path.join(RAW, '07_skincare_16S_sample_info.tsv'), sep='\t', index_col='run')
    rn = pd.read_csv(os.path.join(TAB, '효능판정_시범_런번호.tsv'), sep='\t', dtype=str)
    rn = rn[rn['cohort'] == '07'].set_index('run')
    if not (rn['status'] == 'ok').all():
        raise SystemExit('런번호 표에 ok 가 아닌 행이 있다')
    tot = cnt.pop('total_reads')
    if not (cnt.sum(axis=1) == tot).all():
        raise SystemExit('속 리드 수 합 ≠ total_reads')
    meta = si.loc[cnt.index, ['subject', 'timepoint', 'read_depth_final', 'n_genus_detected']].copy()
    meta['seq_run'] = rn.loc[cnt.index, 'run_number'].astype(int)
    if not (meta['read_depth_final'] == tot).all():
        raise SystemExit('total_reads ≠ read_depth_final')
    # 피험자 · 시점 순으로 정렬 → 한 사람의 시료가 붙어 있게(피험자 안 섞기용)
    meta['tp_i'] = meta['timepoint'].map({t: i for i, t in enumerate(TPS)})
    meta = meta.sort_values(['subject', 'tp_i'])
    cnt = cnt.loc[meta.index]
    chk = meta.groupby('subject', sort=True)['timepoint'].apply(list)
    if len(chk) != 25 or not all(v == TPS for v in chk):
        raise SystemExit('피험자마다 0W · 2W · 4W 가 하나씩이 아니다')
    return cnt, meta


# ── 거리 ─────────────────────────────────────────────────────────────────────
def bray_curtis(cnt):
    p = cnt.values / cnt.values.sum(axis=1, keepdims=True)
    d = np.abs(p[:, None, :] - p[None, :, :]).sum(axis=2) / 2.0      # 행 합 = 1 이므로 분모 = 2
    return d


def clr(cnt):
    x = np.log(cnt.values + 1.0)
    return x - x.mean(axis=1, keepdims=True)


def euclid(z):
    sq = (z ** 2).sum(axis=1)
    d2 = np.clip(sq[:, None] + sq[None, :] - 2 * z @ z.T, 0, None)
    return np.sqrt(d2)


def gower(d):
    n = d.shape[0]
    a = -0.5 * d ** 2
    j = np.eye(n) - np.ones((n, n)) / n
    return j @ a @ j


# ── PERMANOVA ────────────────────────────────────────────────────────────────
def ss_groups(G, lab):
    """lab: (P, n) 정수 라벨 묶음 → (P,) 집단 SS = Σ_g 1_g' G 1_g / n_g  (G 는 이중 중심화)."""
    lab = np.atleast_2d(lab)
    k = lab.max() + 1
    X = (lab[:, :, None] == np.arange(k)[None, None, :]).astype(float)   # P × n × k
    ng = X.sum(axis=1)                                                    # P × k
    GX = np.einsum('nm,pmk->pnk', G, X)
    q = np.einsum('pnk,pnk->pk', X, GX)
    return (q / np.where(ng > 0, ng, 1)).sum(axis=1)


def shuffle_within_blocks(lab, block, P, rng):
    """한 블록(크기 block)이 붙어 있는 라벨을 블록 안에서만 섞은 P 벌."""
    n = lab.size
    nb = n // block
    keys = rng.random((P, nb, block))
    order = np.argsort(keys, axis=2) + (np.arange(nb) * block)[None, :, None]
    return lab[order.reshape(P, n)]


def two_factor(G, subj, tp, rng, P=N_PERM):
    """균형 반복 측정: 거리 ~ 피험자 + 시점. subj · tp 는 0.. 정수 · 피험자 블록이 붙어 있음."""
    n = G.shape[0]
    ns, nt = subj.max() + 1, tp.max() + 1
    sst = np.trace(G)
    ss_s = ss_groups(G, subj)[0]
    ss_t = ss_groups(G, tp)[0]
    df_s, df_t = ns - 1, nt - 1
    df_r = n - 1 - df_s - df_t
    ss_r = sst - ss_s - ss_t
    ms_r = ss_r / df_r
    F_t = (ss_t / df_t) / ms_r
    F_s = (ss_s / df_s) / ms_r
    # 시점: 피험자 안에서 섞음 → ss_s 는 그대로
    perm_t = shuffle_within_blocks(tp, nt, P, rng)
    ss_t_p = ss_groups(G, perm_t)
    F_t_p = (ss_t_p / df_t) / ((sst - ss_s - ss_t_p) / df_r)
    p_t = (np.sum(F_t_p >= F_t - 1e-12) + 1) / (P + 1)
    # 피험자: 시점 안에서 섞음 → ss_t 는 그대로
    idx_by_tp = [np.where(tp == t)[0] for t in range(nt)]
    perm_s = np.empty((P, n), dtype=int)
    for t_idx in idx_by_tp:
        keys = rng.random((P, t_idx.size))
        perm_s[:, t_idx] = subj[t_idx][np.argsort(keys, axis=1)]
    ss_s_p = ss_groups(G, perm_s)
    F_s_p = (ss_s_p / df_s) / ((sst - ss_s_p - ss_t) / df_r)
    p_s = (np.sum(F_s_p >= F_s - 1e-12) + 1) / (P + 1)
    return {
        'n': int(n), 'SS_total': sst,
        'time': {'df': int(df_t), 'SS': ss_t, 'F': F_t, 'R2': ss_t / sst,
                 'omega2': (ss_t - df_t * ms_r) / (sst + ms_r), 'p': p_t,
                 'perm': f'{P} · 피험자 안에서 시점 라벨 섞음'},
        'subject': {'df': int(df_s), 'SS': ss_s, 'F': F_s, 'R2': ss_s / sst,
                    'omega2': (ss_s - df_s * ms_r) / (sst + ms_r), 'p': p_s,
                    'perm': f'{P} · 시점 안에서 피험자 라벨 섞음'},
        'residual': {'df': int(df_r), 'SS': ss_r, 'R2': ss_r / sst},
    }


def one_factor_exact(G, is_b):
    """두 집단 한 요인 · 작은 집단의 모든 배치를 세는 정확 검정."""
    n = G.shape[0]
    nb = int(is_b.sum())
    sst = np.trace(G)
    combos = np.array(list(itertools.combinations(range(n), nb)))
    lab = np.zeros((len(combos), n), dtype=int)
    lab[np.arange(len(combos))[:, None], combos] = 1
    ss_a = ss_groups(G, lab)
    df_a, df_r = 1, n - 2
    F = (ss_a / df_a) / ((sst - ss_a) / df_r)
    obs = ss_groups(G, is_b.astype(int))[0]
    F_obs = (obs / df_a) / ((sst - obs) / df_r)
    ms_r = (sst - obs) / df_r
    return {'n': int(n), 'n_small': nb, 'n_arrangements': int(len(combos)),
            'F': F_obs, 'R2': obs / sst, 'omega2': (obs - df_a * ms_r) / (sst + ms_r),
            'p_exact': float(np.mean(F >= F_obs - 1e-12)),
            'R2_median_random_split': float(np.median(ss_a / sst))}


def centroid_dist(G, lab):
    """집단 중심까지 거리(G 로 계산 · 유클리드가 아닌 BC 에서는 음수가 드물게 생겨 0 으로 자름)."""
    out = np.empty(G.shape[0])
    for g in np.unique(lab):
        i = np.where(lab == g)[0]
        Gg = G[np.ix_(i, i)]
        d2 = np.diag(Gg) - 2 * Gg.mean(axis=1) + Gg.mean()
        out[i] = np.sqrt(np.clip(d2, 0, None))
    return out


def pcoa(G, k=2):
    w, v = np.linalg.eigh(G)
    o = np.argsort(w)[::-1]
    w, v = w[o], v[:, o]
    pos = w[w > 1e-10]
    coords = v[:, :k] * np.sqrt(w[:k])
    return coords, w[:k] / pos.sum()


# ── 실행 ─────────────────────────────────────────────────────────────────────
def main():
    rng = np.random.default_rng(SEED)
    cnt, meta = load()
    subj = pd.factorize(meta['subject'], sort=True)[0]
    tp = meta['tp_i'].values.astype(int)

    prev = (cnt > 0).mean(axis=0)
    keep = prev[prev >= PREV_MIN].index
    missing = [g for g in SIX if g not in cnt.columns]
    if missing:
        raise SystemExit(f'6속 가운데 표에 없는 속: {missing}')
    no6 = cnt.drop(columns=SIX)
    dists = {
        'BC': bray_curtis(cnt),
        'Ait': euclid(clr(cnt)),
        'Ait_p10': euclid(clr(cnt[keep])),
        'BC_no6': bray_curtis(no6),
        'Ait_no6': euclid(clr(no6)),
    }
    labels = {'BC': 'Bray-Curtis (relative abundance)',
              'Ait': 'Aitchison = CLR(count + 1), all genera',
              'Ait_p10': f'Aitchison, genera in >= {int(PREV_MIN*100)}% of samples',
              'BC_no6': 'Bray-Curtis, six 0W-concentrated genera removed',
              'Ait_no6': 'Aitchison, six 0W-concentrated genera removed'}
    six_pct = cnt[SIX].sum(axis=1) / cnt.sum(axis=1) * 100

    res = {'설정': {'n_perm': N_PERM, 'seed': SEED, 'n_samples': int(len(meta)),
                   'n_genera_all': int(cnt.shape[1]), 'n_genera_prev10': int(len(keep)),
                   '6속': SIX, '6속_고른_규칙': '코드 24 · 1 % 문턱 · 한 시점 ≥ 80 % · 다른 시점 ≤ 20 %',
                   '6속_주의': '0W 에 몰렸다는 이유로 고른 속이라 빼면 0W 차이가 줄어드는 몫은 고른 방식 때문이다',
                   'omega2_식': '(SS_효과 − df_효과 · MS_잔차) / (SS_전체 + MS_잔차)',
                   '한계': '0W = 런 242 · 4W = 런 243 — 시점과 런이 완전히 겹쳐 시점 R² 는 시점 + 런 합친 값이다'},
           '런_구성': {}, '깊이_속수': {}, '거리': {}}

    # 런 구성 · 깊이(0 의 수에 영향)
    for t in TPS:
        m = meta[meta['timepoint'] == t]
        res['런_구성'][t] = {str(k): int(v) for k, v in m['seq_run'].value_counts().sort_index().items()}
        res['깊이_속수'][t] = {
            'read_depth_final_mean': float(m['read_depth_final'].mean()),
            'read_depth_final_min': int(m['read_depth_final'].min()),
            'read_depth_final_max': int(m['read_depth_final'].max()),
            'n_genus_detected_mean': float(m['n_genus_detected'].mean()),
            '6속_합_pct_중앙값': float(six_pct[m.index].median()),
            '6속_합_pct_최소': float(six_pct[m.index].min()),
            '6속_합_pct_최대': float(six_pct[m.index].max()),
            '6속_뺀_리드수_평균': float(no6.loc[m.index].sum(axis=1).mean())}
    w2 = meta[meta['timepoint'] == '2W']
    res['런_구성']['2W_런244_피험자'] = sorted(w2.loc[w2['seq_run'] == 244, 'subject'].tolist())
    if res['런_구성']['0W'] != {'242': 25} or res['런_구성']['4W'] != {'243': 25}:
        raise SystemExit('런 구성이 코드 24 결과와 다르다')

    rows = []
    coords_out = meta[['subject', 'timepoint', 'seq_run']].copy()
    for key, D in dists.items():
        G = gower(D)
        r = {'설명': labels[key]}
        r['전체_피험자+시점'] = two_factor(G, subj, tp, rng)
        r['짝'] = {}
        for a, b in [('0W', '4W'), ('0W', '2W'), ('2W', '4W')]:
            i = np.where(np.isin(meta['timepoint'].values, [a, b]))[0]   # 피험자 블록 순서 유지
            tp2 = (meta['timepoint'].values[i] == b).astype(int)
            subj2 = pd.factorize(meta['subject'].values[i], sort=True)[0]
            r['짝'][f'{a}-{b}'] = two_factor(gower(D[np.ix_(i, i)]), subj2, tp2, rng)   # 부분 거리로 다시 중심화
        i2 = np.where(meta['timepoint'].values == '2W')[0]
        r['2W_런241대244'] = one_factor_exact(gower(D[np.ix_(i2, i2)]),
                                           (meta['seq_run'].values[i2] == 244))
        cd = centroid_dist(G, tp)
        r['퍼짐_중심거리평균'] = {t: float(cd[tp == j].mean()) for j, t in enumerate(TPS)}
        res['거리'][key] = r

        a = r['전체_피험자+시점']
        rows.append([key, '전체 75 · 피험자+시점', '시점(=런)', a['n'], a['time']['df'], a['time']['F'],
                     a['time']['R2'], a['time']['omega2'], a['time']['p'], a['time']['perm']])
        rows.append([key, '전체 75 · 피험자+시점', '피험자', a['n'], a['subject']['df'], a['subject']['F'],
                     a['subject']['R2'], a['subject']['omega2'], a['subject']['p'], a['subject']['perm']])
        for pr, s in r['짝'].items():
            rows.append([key, f'짝 {pr} · 피험자+시점', '시점(=런)', s['n'], s['time']['df'], s['time']['F'],
                         s['time']['R2'], s['time']['omega2'], s['time']['p'], s['time']['perm']])
        e = r['2W_런241대244']
        rows.append([key, '2W 25 · 한 요인', '런 241(22) ↔ 244(3)', e['n'], 1, e['F'], e['R2'], e['omega2'],
                     e['p_exact'], f"정확 검정 {e['n_arrangements']} 가지"])

        if key in ('BC', 'Ait', 'BC_no6', 'Ait_no6'):
            c, frac = pcoa(G)
            coords_out[f'{key}_ax1'] = c[:, 0]
            coords_out[f'{key}_ax2'] = c[:, 1]
            r['축_설명비'] = [float(x) for x in frac]

    tab = pd.DataFrame(rows, columns=['거리', '모형', '항', 'n', 'df', 'F', 'R2', 'omega2', 'p', '섞는 법'])
    tab.to_csv(OUT + '.tsv', sep='\t', index=False, float_format='%.4f')
    coords_out.to_csv(OUT + '_좌표.tsv', sep='\t', float_format='%.5f')
    with open(OUT + '.json', 'w', encoding='utf-8') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2, default=float)

    figure(res, coords_out)
    pd.set_option('display.width', 200)
    print(tab.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    print('런 구성:', res['런_구성'])
    print('깊이 · 속 수:', json.dumps(res['깊이_속수'], ensure_ascii=False))
    for k in dists:
        print(k, '퍼짐:', {t: round(v, 3) for t, v in res['거리'][k]['퍼짐_중심거리평균'].items()},
              '2W 무작위 3:22 R² 중앙값:', round(res['거리'][k]['2W_런241대244']['R2_median_random_split'], 4))


def figure(res, co):
    plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                         'ytick.color': INK2, 'text.color': INK})
    fig, axes = plt.subplots(2, 2, figsize=(13, 12))
    panels = [(axes[0, 0], 'BC', 'A  Bray-Curtis PCoA · all genera'),
              (axes[0, 1], 'Ait', 'B  CLR PCA (Aitchison) · all genera'),
              (axes[1, 0], 'BC_no6', 'C  Bray-Curtis PCoA · six 0W genera removed'),
              (axes[1, 1], 'Ait_no6', 'D  CLR PCA (Aitchison) · six 0W genera removed')]
    for ax, key, name in panels:
        r = res['거리'][key]
        fr = r['축_설명비']
        for t in TPS:
            m = co[(co['timepoint'] == t) & ~((co['timepoint'] == '2W') & (co['seq_run'] == 244))]
            run = {'0W': 'run 242', '2W': 'run 241', '4W': 'run 243'}[t]
            ax.scatter(m[f'{key}_ax1'], m[f'{key}_ax2'], s=62, marker=MARK[t], c=COL[t],
                       edgecolors='white', linewidths=1.2, label=f'{t} · {run} (n={len(m)})', zorder=3)
        m = co[(co['timepoint'] == '2W') & (co['seq_run'] == 244)]
        ax.scatter(m[f'{key}_ax1'], m[f'{key}_ax2'], s=110, marker='s', c=COL['2W'],
                   edgecolors=INK, linewidths=1.8, label=f'2W · run 244 (n={len(m)})', zorder=4)
        for _, row in m.iterrows():
            ax.annotate(row['subject'], (row[f'{key}_ax1'], row[f'{key}_ax2']), xytext=(6, 5),
                        textcoords='offset points', fontsize=10, color=INK)
        a = r['전체_피험자+시점']
        ax.set_title(name, loc='left', fontweight='bold', pad=26)
        ax.text(0, 1.015, f"time (= run) R² = {a['time']['R2']:.3f}, p = {a['time']['p']:.4f}  ·  "
                          f"subject R² = {a['subject']['R2']:.3f}",
                transform=ax.transAxes, fontsize=10.5, color=INK2, va='bottom')
        ax.set_xlabel(f'Axis 1 ({fr[0]*100:.1f}%)')
        ax.set_ylabel(f'Axis 2 ({fr[1]*100:.1f}%)')
        ax.grid(True, color=GRID, linewidth=0.8, zorder=0)
        ax.axhline(0, color=GRID, linewidth=0.8, zorder=0)
        ax.axvline(0, color=GRID, linewidth=0.8, zorder=0)
    axes[0, 0].legend(loc='best', fontsize=10, frameon=False)
    fig.text(0.01, 0.008, '07 skincare, cheek, 25 subjects x 3 timepoints. Timepoint and MiSeq run are confounded '
                           '(0W = run 242, 4W = run 243), so the time R² is the combined time + run effect.\n'
                           'PERMANOVA: distance ~ subject + time, 9,999 permutations of time within subject.\n'
                           'Six genera removed in C, D = Acetobacter, Akkermansia, Bacteroides, Lachnospiraceae NK4A136 group, '
                           'Sphingomonas, Wolbachia (at >= 1%, in >= 80% of 0W samples\n'
                           'and <= 20% of samples at each other timepoint). They were chosen for being 0W-concentrated, '
                           'so part of the drop in time R² is by construction.',
             fontsize=9, color=INK2, va='bottom')
    fig.tight_layout(rect=(0, 0.06, 1, 0.99))
    for ext in ('png', 'pdf'):
        fig.savefig(f'{OUT}_그림.{ext}', dpi=300)
    plt.close(fig)


if __name__ == '__main__':
    main()
