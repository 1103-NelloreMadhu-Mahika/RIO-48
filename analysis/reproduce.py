#!/usr/bin/env python3
"""
reproduce.py - rebuilds the numbers reported in the RIO-48 paper from the three
released files in ../data (images.csv, participants.csv, ratings_long.csv).

Usage:  python reproduce.py [--data ../data]

Prints each quantity next to the value printed in the paper and marks it OK or
MISMATCH. Requires pandas, numpy, scipy, scikit-learn (see requirements.txt).
"""
import argparse, os, sys, warnings
import numpy as np, pandas as pd
from scipy import stats
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.metrics import adjusted_rand_score
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression
warnings.filterwarnings("ignore")

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=os.path.join(os.path.dirname(__file__), "..", "data"))
args = ap.parse_args()

img = pd.read_csv(os.path.join(args.data, "images.csv")).set_index("image")
par = pd.read_csv(os.path.join(args.data, "participants.csv")).set_index("participant")
rl = pd.read_csv(os.path.join(args.data, "ratings_long.csv"))

# ----------------------------------------------------------------- helpers
checks = []
def chk(label, paper, value, tol=0.006):
    ok = abs(float(paper) - float(value)) <= tol
    checks.append((label, paper, value, ok))

def wide(col):
    """participant x image matrix of one rating."""
    return rl.pivot(index="participant", columns="image", values=col)

V, A, CON = wide("pleasantness"), wide("arousal"), wide("concern")

keep = par.index[par.included == 1].tolist()
d = par.loc[keep].copy()
d["prace"] = d.race_primary.map({"Black or African American": "Black", "White or Caucasian": "White"})
bw = d[d.prace.isin(["Black", "White"])]
bi, wi = bw.index[bw.prace == "Black"], bw.index[bw.prace == "White"]

single = img[img.mixed_race == 0]
PL = img.index[img.valence == "Pleasant"].tolist()
UN = img.index[img.valence == "Unpleasant"].tolist()
def cell_imgs(vl, pr, matched=False):
    s = single[(single.valence == vl) & (single.picture_race == pr)]
    if matched: s = s[s.matched_subset == 1]
    return s.index.tolist()
def cm(X, imgs, idx): return X.loc[idx, imgs].mean(axis=1)
def dz(x): return x.mean() / x.std(ddof=1)

# ----------------------------------------------------------------- participants
chk("N included", 38, len(keep), 0)
chk("White participants", 18, (d.prace == "White").sum(), 0)
chk("Black participants", 18, (d.prace == "Black").sum(), 0)
chk("women", 21, (d.gender == "Female").sum(), 0)
chk("age M", 22.8, d.age.mean(), 0.05)
chk("age SD", 3.0, d.age.std(), 0.05)
chk("liberal (1-3)", 15, (d.political_1to7 <= 3).sum(), 0)
chk("moderate (4)", 8, (d.political_1to7 == 4).sum(), 0)
chk("conservative (5-7)", 15, (d.political_1to7 >= 5).sum(), 0)
def alpha(X):
    X = X.dropna(); k = X.shape[1]
    return k / (k - 1) * (1 - X.var(ddof=1).sum() / X.sum(axis=1).var(ddof=1))
chk("alpha MEIM", .94, alpha(d[[f"meim_{i}" for i in range(1, 7)]]))
EC_items = ["iri_1", "iri_3", "iri_5", "iri_7", "iri_9", "iri_10", "iri_12"]
PT_items = ["iri_2", "iri_4", "iri_6", "iri_8", "iri_11", "iri_13", "iri_14"]
# participants.csv stores raw item scores; items 2, 3, 7, 8 and 9 are reverse-keyed (6 - x)
iri = d[[f"iri_{i}" for i in range(1, 15)]].copy()
for c in ["iri_2", "iri_3", "iri_7", "iri_8", "iri_9"]: iri[c] = 6 - iri[c]
chk("alpha EC", .76, alpha(iri[EC_items]))
chk("alpha PT", .72, alpha(iri[PT_items]))
chk("EC mean matches stored column", 0, (iri[EC_items].mean(axis=1) - d.iri_empathic_concern).abs().max(), 0.001)
chk("PT mean matches stored column", 0, (iri[PT_items].mean(axis=1) - d.iri_perspective_taking).abs().max(), 0.001)
chk("MEIM M", 3.83, d.meim_mean.mean())
chk("EC M", 3.93, d.iri_empathic_concern.mean())
chk("PT M", 3.78, d.iri_perspective_taking.mean())
chk("excluded", 6, (par.included == 0).sum(), 0)
chk("attention-check exclusions", 2, ((par.included == 0) & (par.attention_checks_failed >= 2)).sum(), 0)

# ----------------------------------------------------------------- IV-A validity
pl, un = cm(V, PL, keep), cm(V, UN, keep)
chk("pleasant M", 6.91, pl.mean()); chk("unpleasant M", 3.15, un.mean()); chk("d_z pleasantness", 2.12, dz(pl - un), 0.01)
apl, aun = cm(A, PL, keep), cm(A, UN, keep)
chk("arousal unpleasant", 5.40, aun.mean()); chk("arousal pleasant", 4.13, apl.mean()); chk("d_z arousal", 0.62, dz(aun - apl), 0.01)
cpl, cun = cm(CON, PL, keep), cm(CON, UN, keep)
chk("concern unpleasant", 4.82, cun.mean()); chk("concern pleasant", 3.19, cpl.mean()); chk("d_z concern", 0.52, dz(cun - cpl), 0.01)
chk("mood pre", 6.55, d.mood_pre_pleasantness.mean()); chk("mood post", 4.63, d.mood_post_pleasantness.mean())
chk("mood d_z", 0.88, dz((d.mood_pre_pleasantness - d.mood_post_pleasantness).dropna()), 0.01)
chk("arousal pre", 3.40, d.mood_pre_arousal.mean()); chk("arousal post", 4.71, d.mood_post_arousal.mean())
chk("arousal pre/post p", .01, stats.ttest_rel(d.mood_pre_arousal, d.mood_post_arousal, nan_policy="omit").pvalue, 0.005)
im, ia, ic = V.loc[keep].mean(), A.loc[keep].mean(), CON.loc[keep].mean()
chk("r pleasantness vs IAPS valence", .97, np.corrcoef(im[img.index], img.iaps_valence_mean)[0, 1])
chk("r arousal vs IAPS arousal", .81, np.corrcoef(ia[img.index], img.iaps_arousal_mean)[0, 1])
chk("r concern vs IAPS valence", -.93, np.corrcoef(ic[img.index], img.iaps_valence_mean)[0, 1])

# clustering and PCA on image rating profiles (38 raters x 3 scales)
prof = pd.concat([V.loc[keep].T, A.loc[keep].T, CON.loc[keep].T], axis=1).loc[img.index]
prof = prof.apply(lambda r: r.fillna(r.mean()), axis=1)
Z = (prof - prof.mean()) / prof.std()
cl2 = fcluster(linkage(Z.values, "ward"), 2, "maxclust")
chk("ARI clusters vs valence", .92, adjusted_rand_score(img.valence, cl2), 0.01)
chk("ARI clusters vs race", .00, adjusted_rand_score(img.picture_race, cl2), 0.01)
chk("images correctly clustered", 47, pd.crosstab(img.valence, cl2).values.max(axis=1).sum(), 0)
within = []
for vl in ["Pleasant", "Unpleasant"]:
    idx = img.index[img.valence == vl]; c = fcluster(linkage(Z.loc[idx].values, "ward"), 2, "maxclust")
    m = (img.loc[idx].mixed_race == 0).values
    within.append(adjusted_rand_score(img.loc[idx][m].picture_race, c[m]))
chk("max within-valence ARI vs race", .04, max(within), 0.01)
pca = PCA(n_components=3).fit(Z.values); sc = pca.transform(Z.values)
chk("PC1 % variance", 52, 100 * pca.explained_variance_ratio_[0], 0.6)
chk("|r| PC1 vs valence norm", .96, abs(np.corrcoef(sc[:, 0], img.iaps_valence_mean)[0, 1]), 0.01)

# ----------------------------------------------------------------- stimulus audit
B, W = single[(single.valence == "Pleasant") & (single.picture_race == "Black")], single[(single.valence == "Pleasant") & (single.picture_race == "White")]
t, p = stats.ttest_ind(W.iaps_valence_mean, B.iaps_valence_mean)
chk("pleasant norm W", 7.60, W.iaps_valence_mean.mean()); chk("pleasant norm B", 7.05, B.iaps_valence_mean.mean())
chk("pleasant norm t", 3.04, t, 0.01); chk("pleasant norm p", .006, p, 0.001)
chk("pleasant luminance W", 116, W.luminance_emotional.mean(), 0.5); chk("pleasant luminance B", 74, B.luminance_emotional.mean(), 0.5)
chk("pleasant luminance p", .004, stats.ttest_ind(W.luminance_emotional, B.luminance_emotional).pvalue, 0.001)
B, W = single[(single.valence == "Unpleasant") & (single.picture_race == "Black")], single[(single.valence == "Unpleasant") & (single.picture_race == "White")]
chk("unpleasant norm W", 2.59, W.iaps_valence_mean.mean()); chk("unpleasant norm B", 2.40, B.iaps_valence_mean.mean())
chk("unpleasant norm p", .50, stats.ttest_ind(W.iaps_valence_mean, B.iaps_valence_mean).pvalue, 0.01)
chk("unpleasant luminance p", .66, stats.ttest_ind(W.luminance_emotional, B.luminance_emotional).pvalue, 0.01)
chk("unpleasant arousal norm B", 5.69, B.iaps_arousal_mean.mean()); chk("unpleasant arousal norm W", 5.24, W.iaps_arousal_mean.mean())
chk("unpleasant arousal norm p", .29, stats.ttest_ind(B.iaps_arousal_mean, W.iaps_arousal_mean).pvalue, 0.01)
# observed cell means over the 36 Black/White participants
chk("observed pleasant W set", 7.00, cm(V, cell_imgs("Pleasant", "White"), bw.index).mean())
chk("observed pleasant B set", 6.84, cm(V, cell_imgs("Pleasant", "Black"), bw.index).mean())
chk("observed unpleasant B set", 3.00, cm(V, cell_imgs("Unpleasant", "Black"), bw.index).mean())
chk("observed unpleasant W set", 3.25, cm(V, cell_imgs("Unpleasant", "White"), bw.index).mean())
chk("observed unpleasant B vs W p", .051, stats.ttest_rel(cm(V, cell_imgs("Unpleasant", "Black"), bw.index), cm(V, cell_imgs("Unpleasant", "White"), bw.index)).pvalue, 0.002)

# matched subset: counts and norms
for vl, nb, nw, vb, vw, ab, aw in [("Pleasant", 7, 8, 7.38, 7.48, 4.63, 4.63), ("Unpleasant", 7, 10, 2.49, 2.49, 5.52, 5.34)]:
    Bm, Wm = img.loc[cell_imgs(vl, "Black", True)], img.loc[cell_imgs(vl, "White", True)]
    chk(f"matched {vl} n Black", nb, len(Bm), 0); chk(f"matched {vl} n White", nw, len(Wm), 0)
    chk(f"matched {vl} valence B", vb, Bm.iaps_valence_mean.mean()); chk(f"matched {vl} valence W", vw, Wm.iaps_valence_mean.mean())
    chk(f"matched {vl} arousal B", ab, Bm.iaps_arousal_mean.mean()); chk(f"matched {vl} arousal W", aw, Wm.iaps_arousal_mean.mean())
chk("matched pleasant luminance B", 75, img.loc[cell_imgs("Pleasant", "Black", True)].luminance_emotional.mean(), 0.5)
chk("matched pleasant luminance W", 123, img.loc[cell_imgs("Pleasant", "White", True)].luminance_emotional.mean(), 0.5)

# ----------------------------------------------------------------- IV-B mixed ANOVA
def mixed_anova(X, matched):
    """2 (participant race, between) x 2 (valence) x 2 (picture race) on the 36 Black/White participants.
    Within-subject effects are tested with contrast scores (unweighted means of the two groups)."""
    C = {}
    for vl in ["Pleasant", "Unpleasant"]:
        for pr in ["Black", "White"]:
            C[(vl, pr)] = cm(X, cell_imgs(vl, pr, matched), bw.index)
    g = bw.prace
    def Fwithin(contrast):
        m1, m2 = contrast[g == "Black"], contrast[g == "White"]
        m = (m1.mean() + m2.mean()) / 2
        s2 = ((len(m1) - 1) * m1.var(ddof=1) + (len(m2) - 1) * m2.var(ddof=1)) / (len(m1) + len(m2) - 2)
        se = np.sqrt(s2 * (1 / len(m1) + 1 / len(m2)) / 4)
        Fm = (m / se) ** 2
        t = stats.ttest_ind(m1, m2).statistic
        return Fm, t ** 2
    dfe = len(bw) - 2
    out = {}
    overall = sum(C.values()) / 4
    out["prace"] = stats.ttest_ind(overall[g == "Black"], overall[g == "White"]).statistic ** 2
    out["prace_dir"] = (overall[g == "White"].mean(), overall[g == "Black"].mean())
    out["valence"], out["valence_x_prace"] = Fwithin((C[("Pleasant", "Black")] + C[("Pleasant", "White")] - C[("Unpleasant", "Black")] - C[("Unpleasant", "White")]) / 2)
    out["picrace"], out["picrace_x_prace"] = Fwithin((C[("Pleasant", "Black")] + C[("Unpleasant", "Black")] - C[("Pleasant", "White")] - C[("Unpleasant", "White")]) / 2)
    out["val_x_picrace"], out["threeway"] = Fwithin((C[("Pleasant", "Black")] - C[("Pleasant", "White")]) - (C[("Unpleasant", "Black")] - C[("Unpleasant", "White")]))
    out["p"] = {k: 1 - stats.f.cdf(v, 1, dfe) for k, v in out.items() if k not in ("prace_dir",)}
    return out, dfe

for nm, X in [("pleasantness", V), ("arousal", A), ("concern", CON)]:
    full, dfe = mixed_anova(X, False); mat, _ = mixed_anova(X, True)
    paper = {"pleasantness": dict(valence=172.80, picrace=5.40, picrace_x_prace=0.12, threeway=0.01, picrace_matched=0.04),
             "arousal": dict(valence=12.46, picrace=0.39, val_x_picrace=2.53),
             "concern": dict(valence=17.89, val_x_picrace=4.23, prace=4.27, prace_matched=4.07, val_x_picrace_matched=0.37)}[nm]
    for k, v in paper.items():
        if k.endswith("_matched"): chk(f"ANOVA {nm} {k} F", v, mat[k[:-8]], 0.02)
        else: chk(f"ANOVA {nm} {k} F", v, full[k], 0.02)
    if nm == "concern":
        w, b = full["prace_dir"]
        chk("concern overall White participants", 4.33, w); chk("concern overall Black participants", 3.70, b)
chk("ANOVA df error", 34, dfe, 0)

# own-group preference d (difference between groups) and cell means, full and matched
def d_ci(x, y):
    sp = np.sqrt((x.var() + y.var()) / 2); se = np.sqrt(x.var() / len(x) + y.var() / len(y)); diff = x.mean() - y.mean()
    return diff / sp, (diff - 1.96 * se) / sp, (diff + 1.96 * se) / sp, stats.ttest_ind(x, y, equal_var=False).pvalue
for matched, tag, exp in [(False, "full", dict(wW=7.44, wB=7.26, bB=6.42, bW=6.56, d=-0.56, lo=-1.21, hi=0.09, p=.10, cbB=4.81, cbW=4.67, cwB=5.39, cwW=5.18, dc=0.54, loc=-0.12, hic=1.19, pc=.12, da=0.50)),
                          (True, "matched", dict(wW=7.38, wB=7.37, bB=6.63, bW=6.47, d=0.22, lo=-0.43, hi=0.87, p=.51, cbB=4.75, cbW=4.73, cwB=5.32, cwW=5.31, dc=0.04, loc=None, hic=None, pc=.90, da=0.05))]:
    Bp, Wp = cell_imgs("Pleasant", "Black", matched), cell_imgs("Pleasant", "White", matched)
    Bu, Wu = cell_imgs("Unpleasant", "Black", matched), cell_imgs("Unpleasant", "White", matched)
    chk(f"{tag} White ppl: W pleasant", exp["wW"], cm(V, Wp, wi).mean()); chk(f"{tag} White ppl: B pleasant", exp["wB"], cm(V, Bp, wi).mean())
    chk(f"{tag} Black ppl: B pleasant", exp["bB"], cm(V, Bp, bi).mean()); chk(f"{tag} Black ppl: W pleasant", exp["bW"], cm(V, Wp, bi).mean())
    dd, lo, hi, p = d_ci(cm(V, Bp, bi) - cm(V, Wp, bi), cm(V, Wp, wi) - cm(V, Bp, wi))
    chk(f"{tag} pleasantness own-group d", exp["d"], dd, 0.01); chk(f"{tag} pleasantness d CI low", exp["lo"], lo, 0.01); chk(f"{tag} pleasantness d CI high", exp["hi"], hi, 0.01); chk(f"{tag} pleasantness d p", exp["p"], p, 0.006)
    chk(f"{tag} Black ppl concern: B unpleasant", exp["cbB"], cm(CON, Bu, bi).mean()); chk(f"{tag} Black ppl concern: W unpleasant", exp["cbW"], cm(CON, Wu, bi).mean())
    chk(f"{tag} White ppl concern: B unpleasant", exp["cwB"], cm(CON, Bu, wi).mean()); chk(f"{tag} White ppl concern: W unpleasant", exp["cwW"], cm(CON, Wu, wi).mean())
    dd, lo, hi, p = d_ci(cm(CON, Bu, bi) - cm(CON, Wu, bi), cm(CON, Wu, wi) - cm(CON, Bu, wi))
    chk(f"{tag} concern own-group d", exp["dc"], dd, 0.01); chk(f"{tag} concern d p", exp["pc"], p, 0.006)
    if exp["loc"] is not None: chk(f"{tag} concern d CI low", exp["loc"], lo, 0.01); chk(f"{tag} concern d CI high", exp["hic"], hi, 0.01)
    dd, *_ = d_ci(cm(A, Bu, bi) - cm(A, Wu, bi), cm(A, Wu, wi) - cm(A, Bu, wi)); chk(f"{tag} arousal own-group d", exp["da"], dd, 0.01)
    if matched:
        dd, *_ = d_ci(cm(V, Bu, bi) - cm(V, Wu, bi), cm(V, Wu, wi) - cm(V, Bu, wi)); chk("matched unpleasantness own-group d", -0.08, dd, 0.01)
        chk("matched Black ppl B vs W pleasant p", .36, stats.ttest_rel(cm(V, Bp, bi), cm(V, Wp, bi)).pvalue, 0.006)

# ----------------------------------------------------------------- IV-C traits (Table II)
tab2 = {"meim_mean": (.09, .05, .08, .41), "iri_empathic_concern": (.46, -.56, .18, .38),
        "iri_perspective_taking": (.34, -.29, -.06, .33), "political_1to7": (.22, .18, -.05, .24)}
for m, exp in tab2.items():
    for lab, y, e in zip(["pleasantness/pleasant", "pleasantness/unpleasant", "arousal/unpleasant", "concern/unpleasant"], [pl, un, aun, cun], exp):
        chk(f"Table II {m} x {lab}", e, stats.spearmanr(d[m], y, nan_policy="omit").statistic, 0.006)
chk("MEIM x concern p", .011, stats.spearmanr(d.meim_mean, cun).pvalue, 0.002)
chk("gender x concern p", .61, stats.ttest_ind(cun[d.gender == "Female"], cun[d.gender == "Male"]).pvalue, 0.01)

# ----------------------------------------------------------------- IV-D variance and baselines
L = rl[rl.participant.isin(keep)].dropna(subset=["concern"]).copy()
chk("trial-level concern ratings", 1820, len(L), 0)
L = L.join(img[["iaps_valence_mean", "iaps_arousal_mean", "valence"]], on="image")
L = L.join(d[["iri_empathic_concern", "iri_perspective_taking", "meim_mean"]], on="participant")
gm = L.concern.mean(); pm = L.groupby("participant").concern.mean(); imn = L.groupby("image").concern.mean()
res = L.concern - L.participant.map(pm) - L.image.map(imn) + gm
vp, vi, vr = pm.var(ddof=1), imn.var(ddof=1), res.var(ddof=1); tot = vp + vi + vr
chk("variance % between images", 16, 100 * vi / tot, 0.6); chk("variance % between participants", 16, 100 * vp / tot, 0.6); chk("variance % residual (trial)", 69, 100 * vr / tot, 0.6)
L["val_cat"] = (L.valence == "Pleasant").astype(float); L["imgs"] = L.image.astype(str)
def design(feats): return pd.get_dummies(L[feats], drop_first=True).astype(float)
def insample(feats): X = design(feats); return LinearRegression().fit(X, L.concern).score(X, L.concern)
def lopo(feats):
    X = design(feats); pr = np.zeros(len(L))
    for p_ in L.participant.unique():
        tr = (L.participant != p_).values; pr[~tr] = LinearRegression().fit(X[tr], L.concern[tr]).predict(X[~tr])
    return 1 - ((L.concern - pr) ** 2).sum() / ((L.concern - gm) ** 2).sum(), np.abs(L.concern - pr).mean()
stim = ["iaps_valence_mean", "iaps_arousal_mean", "val_cat"]; traits = ["iri_empathic_concern", "iri_perspective_taking", "meim_mean"]
chk("stimulus features in-sample R2 %", 13.6, 100 * insample(stim), 0.1)
r2, mae = lopo(stim); chk("stimulus features LOPO R2 %", 10.1, 100 * r2, 0.1); chk("MAE grand mean", 2.07, np.abs(L.concern - gm).mean(), 0.01); chk("MAE stimulus LOPO", 1.91, mae, 0.01)
chk("stimulus + traits in-sample R2 %", 16.3, 100 * insample(stim + traits), 0.1); chk("stimulus + traits LOPO R2 %", 9.2, 100 * lopo(stim + traits)[0], 0.1)
chk("participant + image fixed effects R2 %", 30.5, 100 * insample(["imgs", "participant"]), 0.1)

# power for d = 0.5, alpha .05, power .80 (noncentral t)
def n_paired(dd):
    for n in range(5, 500):
        df = n - 1; tc = stats.t.ppf(.975, df); nc = dd * np.sqrt(n)
        if 1 - stats.nct.cdf(tc, df, nc) + stats.nct.cdf(-tc, df, nc) >= .8: return n
def n_indep(dd):
    for n in range(5, 500):
        df = 2 * n - 2; tc = stats.t.ppf(.975, df); nc = dd * np.sqrt(n / 2)
        if 1 - stats.nct.cdf(tc, df, nc) + stats.nct.cdf(-tc, df, nc) >= .8: return n
chk("power: n within one group", 34, n_paired(0.5), 0); chk("power: n per group between", 64, n_indep(0.5), 0)

# ----------------------------------------------------------------- report
bad = 0
for label, paper, value, ok in checks:
    bad += (not ok)
    print(f"{'OK      ' if ok else 'MISMATCH'} {label:45s} paper={paper!s:8s} computed={float(value):.3f}")
print(f"\n{len(checks)} quantities checked, {bad} mismatches.")
sys.exit(1 if bad else 0)
