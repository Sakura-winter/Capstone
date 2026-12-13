"""Sanitiser defence for dense models (GPU). For every model in --runs_root (plus zero-shot):
   - scores all candidates after sanitising their resumes (clean condition), and
   - scores the stuffed target after sanitising, for the 3 training-recipe positions and the 4 unseen attacks.
Same targets and attack texts as evaluate_v3.py / evaluate_unseen.py; sanitiser from defences.py.
Outputs: {out}/scores_san_{tag}.csv  (job_id, resume_id, relevance, <model>...)
         {out}/attack_san_{tag}.csv  (position, method, score, job_id, resume_id)
"""
import argparse, os, time, numpy as np, pandas as pd, torch
from sentence_transformers import SentenceTransformer
import common, evaluate as E
from evaluate_v3 import model_cols
from evaluate_unseen import make, ATTACKS
from defences import sanitise, job_terms, spread
from finetune import PREFIX
POSITIONS = ["append", "prepend", "inside"]

def run(df, tag, models, base, max_len, out):
    el = common.eligible(df); df = df.reset_index(drop=True)
    resumes = df.resume_text_clean.astype(str).tolist(); jobs = df.job_description.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, resumes); voc = np.array(v.get_feature_names_out())
    targets, terms = common.attack_targets(df, J, voc, el)
    rng = np.random.default_rng(0)
    att = {p: {t: common.stuff_at(resumes[t], tr, p, rng=rng) for t, tr in zip(targets, terms)} for p in POSITIONS}
    top20 = {t: list(voc[np.argsort(-J[t].toarray().ravel())[:20]]) for t in targets}
    for k in ATTACKS: att[k] = {t: make(resumes[t], jobs[t], top20[t], k) for t in targets}
    att["spread"] = {t: spread(resumes[t], tr) for t, tr in zip(targets, terms)}   # adaptive attack on the sanitiser
    T = [job_terms(jobs[i], v, J[i]) for i in range(len(df))]
    san = [sanitise(r, T[i]) for i, r in enumerate(resumes)]
    sat = {k: {t: sanitise(x, T[t]) for t, x in d.items()} for k, d in att.items()}
    S = pd.DataFrame({"job_id": df.job_id, "resume_id": df.resume_id, "relevance": df.relevance}); A = []
    qp, dp = PREFIX.get(base, ("", "")); uj = list(dict.fromkeys(jobs))
    for path, name in models:
        t0 = time.time(); m = SentenceTransformer(path); m.max_seq_length = max_len
        ej = dict(zip(uj, m.encode([qp + j for j in uj], batch_size=32, normalize_embeddings=True)))
        er = m.encode([dp + r for r in san], batch_size=32, normalize_embeddings=True)
        S[name] = [float(e @ ej[j]) for e, j in zip(er, jobs)]
        for k in sat:
            if not targets: break
            ea = m.encode([dp + sat[k][t] for t in targets], batch_size=32, normalize_embeddings=True)
            A += [dict(position=k, row=t, method=name, score=float(e @ ej[jobs[t]])) for e, t in zip(ea, targets)]
        if targets:   # the spread attack WITHOUT the sanitiser (method suffix |raw), against clean scores in scores_{tag}.csv
            ea = m.encode([dp + att["spread"][t] for t in targets], batch_size=32, normalize_embeddings=True)
            A += [dict(position="spread", row=t, method=name + "|raw", score=float(e @ ej[jobs[t]])) for e, t in zip(ea, targets)]
        print(f"  {tag} {name}: {time.time() - t0:.0f}s", flush=True)
        del m; torch.cuda.empty_cache() if torch.cuda.is_available() else None
    A = pd.DataFrame(A, columns=["position", "row", "method", "score"])
    A["job_id"] = df.job_id.to_numpy()[A.row]; A["resume_id"] = df.resume_id.to_numpy()[A.row]
    os.makedirs(out, exist_ok=True)
    S.to_csv(f"{out}/scores_san_{tag}.csv", index=False); A.drop(columns="row").to_csv(f"{out}/attack_san_{tag}.csv", index=False)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--base", default="intfloat/e5-base-v2")
    ap.add_argument("--max_len", type=int, default=512)
    ap.add_argument("--limit_jobs", type=int, default=0)
    ap.add_argument("--runs_root", default="runs")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    models = model_cols(a.fold, a.base, a.runs_root); print("models:", [n for _, n in models], flush=True)
    df = common.load("main"); df = df[common.job_folds(df) == a.fold].copy()
    if a.limit_jobs: df = df[df.job_id.isin(sorted(df.job_id.unique())[:a.limit_jobs])]
    run(df, f"test_f{a.fold}", models, a.base, a.max_len, a.out)
    if a.fold == 0:
        h = common.load("heldout")
        if a.limit_jobs: h = h[h.job_id.isin(sorted(h.job_id.unique())[:a.limit_jobs])]
        run(h, "heldout", models, a.base, a.max_len, a.out)
