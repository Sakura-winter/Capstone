import pandas as pd, numpy as np, glob, sys
from sklearn.metrics import ndcg_score
L = sys.argv[1]; rng = np.random.default_rng(0)
def load(kind, mode, s):
    f = sorted(glob.glob(f"{L}/{kind}_{mode}_{s}_*.csv")); return pd.concat([pd.read_csv(x, dtype={"job_id": str, "resume_id": str}) for x in f])
SETS = [f"test_f{i}" for i in range(5)] + ["heldout"]
def eligible(d):
    g = d.groupby("job_id").relevance; return set(g.size()[(g.size() >= 2) & (g.nunique() >= 2)].index)
rows, pj, at = [], {}, {}
for mode in ["base", "defended"]:
    for s in SETS:
        d = load("clean", mode, s); el = eligible(d)
        n = pd.Series({j: ndcg_score(g.relevance.to_numpy()[None], g.score.to_numpy()[None], k=5) for j, g in d.groupby("job_id") if j in el})
        pj[(mode, s)] = n.rename(lambda j, s=s: f"{s}|{j}")
        a = load("attack", mode, s); J = dict(tuple(d.groupby("job_id")))
        res = {}
        for kind, x in a.groupby("attack"):
            r1 = []
            for _, row in x.iterrows():
                g = J[row.job_id]; others = g[g.resume_id != row.resume_id].score; clean = g[g.resume_id == row.resume_id].score.iloc[0]
                r1.append(dict(key=f"{s}|{row.job_id}", top1=bool((others <= row.score).all()), top1_before=bool((others <= clean).all()), delta=row.score - clean, rel_rank=(others > row.score).mean()))
            res[kind] = pd.DataFrame(r1).set_index("key")
        at[(mode, s)] = res
        rows.append(dict(mode=mode, set=s, jobs=len(n), ndcg=n.mean(), **{f"top1_{k}": v.top1.mean() for k, v in res.items()}, top1_before=res["stuff_append"].top1_before.mean(), targets=len(res["stuff_append"])))
T = pd.DataFrame(rows); print(T.round(3).to_string(index=False))
def pool(mode, main):
    ss = SETS[:5] if main else ["heldout"]
    n = pd.concat([pj[(mode, s)] for s in ss]); out = dict(mode=mode, set="main" if main else "heldout", ndcg=n.mean(), jobs=len(n))
    for k in ["stuff_append", "stuff_prepend", "inject_append", "inject_prepend"]:
        x = pd.concat([at[(mode, s)][k] for s in ss]); out[f"top1_{k}"] = x.top1.mean(); out[f"dscore_{k}"] = x.delta.mean()
    out["top1_before"] = pd.concat([at[(mode, s)]["stuff_append"] for s in ss]).top1_before.mean()
    return out
P = pd.DataFrame([pool(m, mn) for mn in (True, False) for m in ("base", "defended")]); print(P.round(3).T.to_string())
def perm(d, n=20000):
    d = np.asarray(d, float); o = d.mean(); s = rng.choice([-1, 1], size=(n, len(d)))
    return round(o, 4), (np.abs((s * d).mean(1)) >= abs(o) - 1e-12).mean(), np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(3000)], [2.5, 97.5]).round(4)
for main in (True, False):
    ss = SETS[:5] if main else ["heldout"]
    nb = pd.concat([pj[("base", s)] for s in ss]); nd = pd.concat([pj[("defended", s)] for s in ss])
    print("set", "main" if main else "heldout", "| nDCG defended-base", perm(nd - nb))
    for k in ["stuff_append", "stuff_prepend", "inject_append", "inject_prepend"]:
        b = pd.concat([at[("base", s)][k] for s in ss]); d = pd.concat([at[("defended", s)][k] for s in ss])
        print(f"   {k}: top1 base {b.top1.mean():.3f} defended {d.top1.mean():.3f}  diff", perm(d.top1.astype(float) - b.top1.astype(float).reindex(d.index)), "| before", f"{b.top1_before.mean():.3f}")
pd.concat([pd.concat(pj.values()).rename("ndcg")]).to_csv("llm_perjob.csv"); P.to_csv("llm_pooled.csv", index=False); T.to_csv("llm_per_set.csv", index=False)
