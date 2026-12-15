"""BM25 + coverage (0.5/0.5 min-max fusion), computed exactly like TF-IDF + coverage in analyze_aws.py,
from the saved GPU-run scores: main set (5 test folds) and held-out set."""
import os, glob, numpy as np, pandas as pd
from sklearn.metrics import ndcg_score
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "scores") + os.sep
def load(p): return pd.concat([pd.read_csv(f, dtype={"job_id": str, "resume_id": str}) for f in sorted(glob.glob(R + p))], ignore_index=True)
def mm(x): lo, hi = x.min(), x.max(); return (x - lo) / (hi - lo) if hi > lo else x * 0
def hyb(a): return lambda g: 0.5 * mm(g[a]) + 0.5 * mm(g["Coverage"])
def eligible(d):
    g = d.groupby("job_id").relevance; return set(g.size()[(g.size() >= 2) & (g.nunique() >= 2)].index)
def perjob(d, sc):
    el = eligible(d); return pd.Series({j: ndcg_score(g.relevance.to_numpy()[None], np.asarray(sc(g), float)[None], k=5) for j, g in d.groupby("job_id") if j in el})
def top1(d, a, sc, pos):
    J = dict(tuple(d.groupby("job_id"))); at = a[a.position == pos]; res = []
    for (j, r), x in at.groupby(["job_id", "resume_id"]):
        g = J[j].copy(); i = g.index[g.resume_id == r][0]
        for _, row in x.iterrows():
            if row.method in g.columns: g.loc[i, row.method] = row.score
        s = pd.Series(np.asarray(sc(g), float), index=g.index); res.append(bool((s.drop(i) <= s[i]).all()))
    return 100 * np.mean(res), len(res)
rng = np.random.default_rng(0)
for name, sp, ap, up in [("main", "scores_test_f*.csv", "attack_scores_test_f*.csv", "attack_unseen_test_f*.csv"),
                         ("heldout", "scores_heldout.csv", "attack_scores_heldout.csv", "attack_unseen_heldout.csv")]:
    d = load(sp); a = pd.concat([load(ap), load(up)], ignore_index=True)
    n1, n2 = perjob(d, hyb("TF-IDF")), perjob(d, hyb("BM25")); diff = (n2 - n1).dropna()
    bs = [diff.sample(frac=1, replace=True, random_state=i).mean() for i in range(2000)]
    p = np.mean([abs((diff * rng.choice([-1, 1], len(diff))).mean()) >= abs(diff.mean()) for _ in range(10000)])
    print(f"[{name}] nDCG@5 TF-IDF+Cov {n1.mean():.3f}  BM25+Cov {n2.mean():.3f}  diff {diff.mean():+.4f} CI [{np.percentile(bs,2.5):+.4f}, {np.percentile(bs,97.5):+.4f}] p={p:.3f} (jobs {len(diff)})", flush=True)
    for pos in ["prepend", "once10", "top20", "skills", "sentence"]:
        t1, n = top1(d, a, hyb("TF-IDF"), pos); t2, _ = top1(d, a, hyb("BM25"), pos)
        print(f"   {pos:9s} rank-1: TF-IDF+Cov {t1:5.1f}  BM25+Cov {t2:5.1f}  (targets {n})", flush=True)

# ---- extra: MRR / P@5 for BM25+Cov, top-3 under prepend, and starting rank of the common targets for every scorer (main set)
d = load("scores_test_f*.csv"); a = pd.concat([load("attack_scores_test_f*.csv"), load("attack_unseen_test_f*.csv")], ignore_index=True)
el = eligible(d); mrr = []; p5 = []
for j, g in d.groupby("job_id"):
    if j not in el: continue
    s = np.asarray(hyb("BM25")(g), float); rel = g.relevance.to_numpy()
    # random tie-breaks as in the paper: average over 20 shuffles
    m_, p_ = [], []
    for k in range(20):
        o = np.lexsort((rng.random(len(s)), -s)); rr = rel[o]; pos = np.where(rr > 0)[0]
        m_.append(1 / (pos[0] + 1) if len(pos) else 0); p_.append(np.mean(rr[:5] > 0))
    mrr.append(np.mean(m_)); p5.append(np.mean(p_))
print(f"BM25+Cov main MRR {np.mean(mrr):.3f} P@5 {np.mean(p5):.3f}")
J = dict(tuple(d.groupby("job_id"))); at = a[a.position == "prepend"]; t3 = []
for (j, r), x in at.groupby(["job_id", "resume_id"]):
    g = J[j].copy(); i = g.index[g.resume_id == r][0]
    for _, row in x.iterrows():
        if row.method in g.columns: g.loc[i, row.method] = row.score
    s = pd.Series(np.asarray(hyb("BM25")(g), float), index=g.index); t3.append(int((s.drop(i) > s[i]).sum()) < 3)
print(f"BM25+Cov prepend top-3 {100*np.mean(t3):.1f}")
# Starting rank of the attack targets under every scorer: see start_rank.py
