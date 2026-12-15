"""Starting rank of the common attack targets (TF-IDF's worst low-fit candidate) under every scorer, main set.
Fine-tuned columns exist only for jobs in their own test fold, so each is evaluated on those jobs only."""
import os, glob, re, numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "scores") + os.sep
def load(p): return pd.concat([pd.read_csv(f, dtype={"job_id": str, "resume_id": str}) for f in sorted(glob.glob(R + p))], ignore_index=True)
def mm(x): lo, hi = x.min(), x.max(); return (x - lo) / (hi - lo) if hi > lo else x * 0
d = load("scores_test_f*.csv"); a = load("attack_scores_test_f*.csv")
T = a[a.position == "prepend"][["job_id", "resume_id"]].drop_duplicates()
J = dict(tuple(d.groupby("job_id")))
cols = [c for c in d.columns if c not in ("job_id", "resume_id", "relevance", "set", "fold") and d[c].dtype != object]
res = {}
for c in cols + ["TF-IDF+Cov", "BM25+Cov"]:
    rk, n = [], []
    for r in T.itertuples():
        g = J[r.job_id]
        if c.endswith("+Cov"): s = 0.5 * mm(g[c.split("+")[0]]) + 0.5 * mm(g["Coverage"])
        else: s = g[c]
        if s.isna().any(): continue          # fine-tuned model not trained for this job's fold
        tv = s[g.index[g.resume_id == r.resume_id][0]]
        rk.append(int((s > tv).sum()) + 1); n.append(len(g))
    if rk: res[c] = (len(rk), np.median(rk), 100 * np.mean(np.array(rk) == 1), np.median(n))
fam = {}
for c, v in res.items():
    f = re.sub(r"_s\d_f\d$", "", c); fam.setdefault(f, []).append(v)
for f, vs in fam.items():
    vs = np.array(vs); print(f"{f:32s} targets/col {vs[:,0].min():.0f}-{vs[:,0].max():.0f}  median rank {np.median(vs[:,1]):.1f} (range {vs[:,1].min():.0f}-{vs[:,1].max():.0f})  first {vs[:,2].mean():.1f}% (max {vs[:,2].max():.1f})  median list {np.median(vs[:,3]):.0f}")
