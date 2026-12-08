"""Evaluation v3: saves RAW SCORES for every candidate (clean) and for every attacked target (3 positions),
so that all metrics, fusions (e.g. robust model + Coverage) and attack statistics can be computed offline.

  python evaluate_v3.py --fold 0           # main-set fold 0 (+ held-out set, scored with the fold-0 models)
Outputs (results/):  scores_<tag>.csv, attack_scores_<tag>.csv, attack_ranks_<tag>.csv
"""
import argparse, glob, os, time, numpy as np, pandas as pd, torch
from sentence_transformers import SentenceTransformer
import common, evaluate as E
from finetune import PREFIX

POSITIONS = ("append", "prepend", "inside")
LEX = ["TF-IDF", "BM25", "Coverage"]

def model_cols(fold, base, runs_root="runs"):
    runs = sorted(glob.glob(f"{runs_root}/{base.split('/')[-1]}_*_f{fold}/model"))
    return [(base, base.split("/")[-1] + "_zeroshot")] + [(r, r.split(os.sep)[-2]) for r in runs]

def score_set(df, tag, models, base, max_len, out="results"):
    el = common.eligible(df); df = df.reset_index(drop=True)
    resumes = df.resume_text_clean.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, resumes)
    df["BM25"] = E.bm25_scores(df, resumes); df["Coverage"] = E.coverage(df, resumes)
    voc = np.array(v.get_feature_names_out())
    targets, terms = common.attack_targets(df, J, voc, el)
    rng = np.random.default_rng(0)
    att = {p: {t: common.stuff_at(resumes[t], tr, p, rng=rng) for t, tr in zip(targets, terms)} for p in POSITIONS}
    A = []   # attacked raw scores of targets
    for p in (POSITIONS if targets else ()):
        stuffed = list(resumes)
        for t in targets: stuffed[t] = att[p][t]
        R2 = v.transform([stuffed[t] for t in targets]); tf = np.asarray(R2.multiply(J[targets]).sum(1)).ravel()
        bm = E.bm25_scores(df, stuffed)[targets]; cov = E.coverage(df.loc[targets], [stuffed[t] for t in targets])
        for i, t in enumerate(targets):
            A += [dict(position=p, row=t, method="TF-IDF", score=tf[i]), dict(position=p, row=t, method="BM25", score=bm[i]),
                  dict(position=p, row=t, method="Coverage", score=cov[i])]
    qp, dp = PREFIX.get(base, ("", ""))
    jobs = df.job_description.astype(str).tolist(); uj = list(dict.fromkeys(jobs))
    for path, name in models:
        t0 = time.time()
        m = SentenceTransformer(path, trust_remote_code=True); m.max_seq_length = max_len
        ej = dict(zip(uj, m.encode([qp + t for t in uj], batch_size=32, normalize_embeddings=True)))
        er = m.encode([dp + t for t in resumes], batch_size=32, normalize_embeddings=True)
        df[name] = [float(e @ ej[j]) for e, j in zip(er, jobs)]
        for p in (POSITIONS if targets else ()):
            ea = m.encode([dp + att[p][t] for t in targets], batch_size=32, normalize_embeddings=True)
            for e, t in zip(ea, targets): A.append(dict(position=p, row=t, method=name, score=float(e @ ej[jobs[t]])))
        print(f"  {name}: {time.time() - t0:.0f}s", flush=True)
        del m; torch.cuda.empty_cache() if torch.cuda.is_available() else None
    cols = LEX + [n for _, n in models]
    os.makedirs(out, exist_ok=True)
    df[["job_id", "resume_id", "relevance"] + cols].to_csv(f"{out}/scores_{tag}.csv", index=False)
    A = pd.DataFrame(A, columns=["position", "row", "method", "score"]); A["job_id"] = df.job_id.to_numpy()[A.row]; A["resume_id"] = df.resume_id.to_numpy()[A.row]
    A.drop(columns="row").to_csv(f"{out}/attack_scores_{tag}.csv", index=False)
    # quick summary: nDCG@5 and attack rank-1 rate (others keep clean scores)
    R = []
    for c in cols:
        s, _ = common.evaluate(df, c)
        row = dict(method=c, ndcg=s["ndcg"])
        for p in POSITIONS:
            a = A[(A.method == c) & (A.position == p)]; top1 = []
            for _, r in a.iterrows():
                g = df[df.job_id == r.job_id]; others = g[g.resume_id != r.resume_id][c]
                top1.append(bool((others <= r.score).all()))
            row[f"top1_{p}"] = np.mean(top1)
        R.append(row)
    R = pd.DataFrame(R); R.to_csv(f"{out}/summary_{tag}.csv", index=False)
    print(R.round(3).to_string(index=False), flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--base", default="intfloat/e5-base-v2")
    ap.add_argument("--max_len", type=int, default=512)
    ap.add_argument("--limit_jobs", type=int, default=0, help="debug only")
    ap.add_argument("--runs_root", default="runs")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    models = model_cols(a.fold, a.base, a.runs_root); print("models:", [n for _, n in models], flush=True)
    df = common.load("main"); df = df[common.job_folds(df) == a.fold].copy()
    if a.limit_jobs: df = df[df.job_id.isin(sorted(df.job_id.unique())[:a.limit_jobs])]
    score_set(df, f"test_f{a.fold}", models, a.base, a.max_len, a.out)
    if a.fold == 0:
        h = common.load("heldout")
        if a.limit_jobs: h = h[h.job_id.isin(sorted(h.job_id.unique())[:a.limit_jobs])]
        score_set(h, "heldout", models, a.base, a.max_len, a.out)
