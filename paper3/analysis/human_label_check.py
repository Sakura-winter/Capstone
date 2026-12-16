"""Paper 3, Limitations: LLM screener vs TF-IDF on the human labels.

Human labels (202 pairs, 30 jobs) were collected for the human-label study and are
not stored in this repository while labelling is ongoing. Point the script to the
labels with environment variables:
  HL_SUMIT   CSV with pair_id,label (one author, all 202 pairs)
  HL_KEY     CSV with pair_id,job,job_id,resume_id (pair key)
  HL_DOUBLE  CSV with job_id,resume_id,mate (labels of the other authors, 122 pairs)
Scores: robustness/results/llm/Qwen2.5-7B-Instruct (clean_base_test_*) and
paper/analysis/scores_compact.csv (tfidf_score).
"""
import os, glob, numpy as np, pandas as pd
from sklearn.metrics import ndcg_score

T = {"dtype": {"job_id": str, "resume_id": str}}
S = pd.read_csv(os.environ["HL_SUMIT"], dtype=str)[["pair_id", "label"]]
K = pd.read_csv(os.environ["HL_KEY"], dtype=str)[["pair_id", "job_id", "resume_id"]]
D = pd.read_csv(os.environ["HL_DOUBLE"], **T)[["job_id", "resume_id", "mate"]]
Q = pd.concat(pd.read_csv(f, **T) for f in glob.glob("robustness/results/llm/Qwen2.5-7B-Instruct/clean_base_test_*.csv"))
SC = pd.read_csv("paper/analysis/scores_compact.csv", **T)[["job_id", "resume_id", "tfidf_score"]]

M = (S.merge(K, on="pair_id").merge(Q[["job_id", "resume_id", "score"]], on=["job_id", "resume_id"])
      .merge(SC, on=["job_id", "resume_id"]))
M["h"] = M.label.astype(int)
O = D.merge(M[["job_id", "resume_id", "score", "tfidf_score"]], on=["job_id", "resume_id"])

def per_job(df, lab, sc):
    return {j: ndcg_score([g[lab].astype(int).values], [g[sc].values], k=5)
            for j, g in df.groupby("job_id") if g[lab].nunique() > 1}

rng = np.random.default_rng(0)
for name, df, lab in [("one author, 202 pairs", M, "h"), ("other authors, 122 pairs", O, "mate")]:
    a, b = per_job(df, lab, "score"), per_job(df, lab, "tfidf_score")
    d = np.array([a[j] - b[j] for j in a])
    null = np.array([(d * rng.choice([-1, 1], len(d))).mean() for _ in range(20000)])
    p = (np.abs(null) >= abs(d.mean())).mean()
    print(f"{name}: jobs={len(d)} LLM={np.mean(list(a.values())):.3f} TF-IDF={np.mean(list(b.values())):.3f} "
          f"diff={d.mean():+.3f} p={p:.3g}")
