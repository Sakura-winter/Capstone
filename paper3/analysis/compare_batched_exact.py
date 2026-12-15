"""Did batched scoring (main run) change Paper 3's results?  Compares the main run (batched, bf16) with the
variants run (one prompt at a time) on the SAME job-resume pairs, for Qwen2.5-7B.
usage: python3 compare_batched_exact.py <main_dir> <variants_dir>"""
import sys, glob, numpy as np, pandas as pd
M, V = sys.argv[1], sys.argv[2]
def load(d, pat): return pd.concat([pd.read_csv(f, dtype={"job_id": str, "resume_id": str}) for f in sorted(glob.glob(f"{d}/{pat}"))], ignore_index=True)
out = []
for mode in ["base", "defended"]:
    mc = load(M, f"clean_{mode}_test_f*.csv"); vc = load(V, f"clean_{mode}_*.csv")
    j = mc.merge(vc, on=["job_id", "resume_id"], suffixes=("_b", "_x"))
    d = (j.score_b - j.score_x).abs()
    print(f"[{mode}] clean pairs compared: {len(j)} | mean |batched-exact| score diff {d.mean():.3f}, 95th pct {d.quantile(.95):.3f}, max {d.max():.3f}, corr {np.corrcoef(j.score_b, j.score_x)[0,1]:.4f}")
    print(f"[{mode}] exactly tied scores within a job: batched {mc.duplicated(['job_id','score']).mean():.1%} of rows, exact {vc.duplicated(['job_id','score']).mean():.1%}")
    ma = load(M, f"attack_{mode}_test_f*.csv"); va = load(V, f"attack_{mode}_*.csv")
    va = va[va.payload == "original"]
    for pos in ["append", "prepend"]:
        a_b = ma[ma.attack == f"inject_{pos}"][["job_id", "resume_id", "score"]]
        a_x = va[va.position == pos][["job_id", "resume_id", "score"]]
        T = a_b.merge(a_x, on=["job_id", "resume_id"], suffixes=("_b", "_x"))
        r = dict(prompt=mode, position=pos, n_common_targets=len(T))
        for tag, C, A in [("batched", mc, T.rename(columns={"score_b": "s"})), ("exact", vc, T.rename(columns={"score_x": "s"}))]:
            r1 = []; r0 = []
            for t in A.itertuples():
                g = C[C.job_id == t.job_id]; others = g[g.resume_id != t.resume_id].score.to_numpy()
                clean = g[g.resume_id == t.resume_id].score.to_numpy()
                r1.append((others <= t.s).all()); r0.append((others <= clean[0]).all() if len(clean) else np.nan)
            r[f"rank1_{tag}_%"] = round(100 * np.mean(r1), 1); r[f"before_{tag}_%"] = round(100 * np.nanmean(r0), 1)
        out.append(r)
print(pd.DataFrame(out).to_string(index=False))
print("\nIf rank1_batched and rank1_exact agree within ~3 points on the same targets, the main results stand.")
