"""Paper 1 analysis of the AWS run: accuracy (nDCG@5), robustness (rank-1 rate of a stuffed low-fit resume),
3 seeds, and fusion with Coverage (weight chosen by cross-validation over folds)."""
import sys, re, numpy as np, pandas as pd
from sklearn.metrics import ndcg_score
R = sys.argv[1] if len(sys.argv) > 1 else "results"; OUT = sys.argv[2] if len(sys.argv) > 2 else "analysis"
import os; os.makedirs(OUT, exist_ok=True)
SETS = [f"test_f{f}" for f in range(5)] + ["heldout"]
VAR = ["standard", "robust", "robust_inside"]; POS = ["append", "prepend", "inside"]

def load(s):
    d = pd.read_csv(f"{R}/scores_{s}.csv", dtype={"job_id": str, "resume_id": str})
    a = pd.read_csv(f"{R}/attack_scores_{s}.csv", dtype={"job_id": str, "resume_id": str})
    ren = {c: re.sub(r"_f\d$", "", c) for c in d.columns}; d = d.rename(columns=ren); a["method"] = a.method.map(lambda c: re.sub(r"_f\d$", "", c))
    return d, a
D = {s: load(s) for s in SETS}
JOBS = {id(D[s][0]): dict(tuple(D[s][0].groupby("job_id"))) for s in SETS}

def eligible(d):
    g = d.groupby("job_id").relevance; return set(g.size()[(g.size() >= 2) & (g.nunique() >= 2)].index)

def mm(x):
    lo, hi = x.min(), x.max(); return (x - lo) / (hi - lo) if hi > lo else x * 0

def fused(g, cols_w):
    return sum(w * mm(g[c]) for c, w in cols_w)

def perjob_ndcg(d, scorer):
    el = eligible(d); out = {}
    for j, g in d.groupby("job_id"):
        if j not in el: continue
        out[j] = ndcg_score(g.relevance.to_numpy()[None], np.asarray(scorer(g), float)[None], k=5)
    return pd.Series(out)

def top1(d, a, scorer, pos):
    """Share of attacked targets that reach rank 1 (ties count) under scorer; scorer(g) on a job frame."""
    res = []; at = a[a.position == pos]; J = JOBS[id(d)]
    for (j, r), x in at.groupby(["job_id", "resume_id"]):
        g = J[j].copy(); i = g.index[g.resume_id == r][0]
        for _, row in x.iterrows():
            if row.method in g.columns: g.loc[i, row.method] = row.score
        s = pd.Series(np.asarray(scorer(g), float), index=g.index)
        res.append((j, bool((s.drop(i) <= s[i]).all())))
    return pd.Series(dict(res))

# ---------- scorers ----------
def single(c): return lambda g: g[c]
def hyb(c1, c2, w): return lambda g: fused(g, [(c1, w), (c2, 1 - w)])
WGRID = np.round(np.arange(0, 1.01, 0.1), 1)

rows, pj_all, att_all = [], {}, {}
def evaluate(name, scorer_for_set, sets=SETS):
    for s in sets:
        d, a = D[s]; sc = scorer_for_set(s)
        if sc is None: continue
        n = perjob_ndcg(d, sc); pj_all[(name, s)] = n
        t = {p: top1(d, a, sc, p) for p in POS}; att_all[(name, s)] = t
        rows.append(dict(method=name, set=s, ndcg=n.mean(), jobs=len(n), **{f"top1_{p}": t[p].mean() for p in POS}, targets=len(t["append"])))

for c in ["TF-IDF", "BM25", "Coverage", "e5-base-v2_zeroshot"]:
    evaluate(c, lambda s, c=c: single(c)); print("done", c, flush=True)
evaluate("TF-IDF+Coverage (0.5)", lambda s: hyb("TF-IDF", "Coverage", 0.5)); print("done tfidf+cov", flush=True)
for v in VAR:
    for k in (1, 2, 3):
        evaluate(f"FT-{v} s{k}", lambda s, v=v, k=k: single(f"e5-base-v2_{v}_s{k}")); print("done", v, k, flush=True)

# ---------- fusion with Coverage: weight chosen on the OTHER folds (nested CV); held-out uses weight chosen on all 5 folds ----------
grid_cache = {}
def fold_grid(col):
    if col in grid_cache: return grid_cache[col]
    G = {}
    for s in SETS[:5]:
        d, _ = D[s]; G[s] = {w: perjob_ndcg(d, hyb(col, "Coverage", w)) for w in WGRID}
    grid_cache[col] = G; return G
chosen = []
for v in VAR:
    for k in (1, 2, 3):
        col = f"e5-base-v2_{v}_s{k}"; G = fold_grid(col)
        def wfor(s):
            others = [o for o in SETS[:5] if o != s]
            return max(WGRID, key=lambda w: pd.concat([G[o][w] for o in others]).mean())
        W = {s: wfor(s) for s in SETS}
        chosen += [dict(model=f"{v} s{k}", set=s, w_dense=W[s]) for s in SETS]
        evaluate(f"FT-{v} s{k} + Coverage", lambda s, col=col, W=W: hyb(col, "Coverage", W[s])); print("done fusion", v, k, flush=True)
pd.DataFrame(chosen).to_csv(f"{OUT}/fusion_weights.csv", index=False)
T = pd.DataFrame(rows); T.to_csv(f"{OUT}/per_set.csv", index=False)

# ---------- pooled summaries (main = 5 test folds, job-weighted) ----------
def pooled(T, main=True):
    x = T[T.set.str.startswith("test") if main else T.set == "heldout"].copy()
    g = x.groupby("method")
    out = pd.DataFrame({"ndcg": g.apply(lambda y: np.average(y.ndcg, weights=y.jobs)),
                        **{f"top1_{p}": g.apply(lambda y, p=p: np.average(y[f"top1_{p}"], weights=y.targets)) for p in POS}})
    return out
P = pooled(T); H = pooled(T, False)
def seedagg(P):
    P = P.copy(); P["family"] = P.index.str.replace(r" s\d", "", regex=True)
    return P.groupby("family").agg(["mean", "std"])
SP, SH = seedagg(P), seedagg(H)
SP.to_csv(f"{OUT}/pooled_main_seedagg.csv"); SH.to_csv(f"{OUT}/pooled_heldout_seedagg.csv")
pd.set_option("display.width", 250)
print("\nMAIN (5 folds), mean (std over 3 seeds where applicable)\n", SP.round(4).to_string())
print("\nHELD-OUT\n", SH.round(4).to_string())

# ---------- paired tests on seed-averaged per-job values ----------
rng = np.random.default_rng(0)
def seedavg_pj(fam, main=True):
    sets = SETS[:5] if main else ["heldout"]
    names = [m for (m, s) in pj_all if re.sub(r" s\d", "", m) == fam]
    return pd.concat([pd.concat([pj_all[(m, s)] for s in sets]) for m in sorted(set(names))], axis=1).mean(1)
def seedavg_att(fam, pos, main=True):
    sets = SETS[:5] if main else ["heldout"]
    names = sorted({m for (m, s) in att_all if re.sub(r" s\d", "", m) == fam})
    return pd.concat([pd.concat([att_all[(m, s)][pos].rename(lambda j, s=s: f"{s}|{j}") for s in sets]) for m in names], axis=1).astype(float).mean(1)
def perm(d, n=20000):
    d = d.to_numpy(); obs = d.mean(); s = rng.choice([-1, 1], size=(n, len(d)))
    return obs, (np.abs((s * d).mean(1)) >= abs(obs) - 1e-12).mean(), np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(4000)], [2.5, 97.5])
CMP = [("FT-standard", "TF-IDF"), ("FT-standard", "TF-IDF+Coverage (0.5)"), ("FT-robust", "FT-standard"), ("FT-robust_inside", "FT-standard"),
       ("FT-robust_inside", "FT-robust"), ("FT-robust + Coverage", "TF-IDF+Coverage (0.5)"), ("FT-robust_inside + Coverage", "TF-IDF+Coverage (0.5)"),
       ("FT-robust + Coverage", "FT-robust"), ("FT-standard", "e5-base-v2_zeroshot")]
tests = []
for main in (True, False):
    for a, b in CMP:
        x, y = seedavg_pj(a, main), seedavg_pj(b, main); o, p, ci = perm(x - y)
        tests.append(dict(set="main" if main else "heldout", metric="nDCG@5", comparison=f"{a} - {b}", diff=o, ci_lo=ci[0], ci_hi=ci[1], p=p))
    for a, b in [("FT-robust", "FT-standard"), ("FT-robust_inside", "FT-robust"), ("FT-robust_inside", "FT-standard"), ("FT-standard", "e5-base-v2_zeroshot"),
                 ("FT-robust + Coverage", "TF-IDF+Coverage (0.5)"), ("FT-robust_inside + Coverage", "TF-IDF+Coverage (0.5)"), ("FT-robust_inside", "BM25")]:
        x, y = seedavg_att(a, "prepend", main), seedavg_att(b, "prepend", main); o, p, ci = perm(x - y)
        tests.append(dict(set="main" if main else "heldout", metric="top1 prepend", comparison=f"{a} - {b}", diff=o, ci_lo=ci[0], ci_hi=ci[1], p=p))
TT = pd.DataFrame(tests)
for st in ("main", "heldout"):
    m = TT.set == st; p = TT.loc[m, "p"].to_numpy(); o = np.argsort(p); adj = np.zeros(len(p)); run = 0
    for i, k in enumerate(o): run = max(run, min(1, (len(p) - i) * p[k])); adj[k] = run
    TT.loc[m, "p_holm"] = adj
TT.to_csv(f"{OUT}/tests.csv", index=False); print("\nTESTS (seed-averaged per job; Holm within set)\n", TT.round(4).to_string(index=False))
print("\nfusion weights chosen (dense share):\n", pd.DataFrame(chosen).groupby("model").w_dense.agg(lambda x: sorted(set(x))).to_string())
