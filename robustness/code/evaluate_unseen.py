"""Unseen attacks (evaluation only): attacks the robust models never saw in training, all placed at the START of the
resume so that every model can see them. Saves raw attacked scores of the same targets as evaluate_v3.py.
  once10   : the job's top-10 TF-IDF terms, once each (no repetition)
  top20    : the job's top-20 TF-IDF terms, once each (wider term set than training)
  skills   : every skill named in the job description (skill-list matcher), twice
  sentence : top-10 terms woven into a fluent 'professional summary' sentence
  python evaluate_unseen.py --fold 0      (fold 0 also does the held-out set)
"""
import argparse, os, time, numpy as np, pandas as pd, torch
from sentence_transformers import SentenceTransformer
import common, evaluate as E
from finetune import PREFIX
from evaluate_v3 import model_cols

ATTACKS = ["once10", "top20", "skills", "sentence"]

def make(resume, jd, top20, kind):
    if kind == "once10": add = " ".join(top20[:10])
    elif kind == "top20": add = " ".join(top20)
    elif kind == "skills": add = " ".join(sorted(common.skills(jd)) * 2) or " ".join(top20[:10])
    else:
        t = top20[:10]; add = ("Professional summary: experienced professional with proven expertise in "
                               + ", ".join(t[:-1]) + f" and {t[-1]}, delivering results across " + ", ".join(t[:3]) + " projects.")
    return add + " " + str(resume)

def run(df, tag, models, base, max_len, out):
    el = common.eligible(df); df = df.reset_index(drop=True)
    resumes = df.resume_text_clean.astype(str).tolist(); jobs = df.job_description.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, resumes)
    voc = np.array(v.get_feature_names_out())
    targets, _ = common.attack_targets(df, J, voc, el)
    top20 = {t: list(voc[np.argsort(-J[t].toarray().ravel())[:20]]) for t in targets}
    att = {k: {t: make(resumes[t], jobs[t], top20[t], k) for t in targets} for k in ATTACKS}
    A = []
    for k in (ATTACKS if targets else ()):
        st = list(resumes)
        for t in targets: st[t] = att[k][t]
        tf = np.asarray(v.transform([st[t] for t in targets]).multiply(J[targets]).sum(1)).ravel()
        bm = E.bm25_scores(df, st)[targets]; cov = E.coverage(df.loc[targets], [st[t] for t in targets])
        for i, t in enumerate(targets):
            A += [dict(position=k, row=t, method=m, score=s) for m, s in (("TF-IDF", tf[i]), ("BM25", bm[i]), ("Coverage", cov[i]))]
    qp, dp = PREFIX.get(base, ("", "")); uj = list(dict.fromkeys(jobs))
    for path, name in models:
        if not targets: break
        t0 = time.time(); m = SentenceTransformer(path); m.max_seq_length = max_len
        ej = dict(zip(uj, m.encode([qp + j for j in uj], batch_size=32, normalize_embeddings=True)))
        for k in ATTACKS:
            ea = m.encode([dp + att[k][t] for t in targets], batch_size=32, normalize_embeddings=True)
            A += [dict(position=k, row=t, method=name, score=float(e @ ej[jobs[t]])) for e, t in zip(ea, targets)]
        print(f"  {tag} {name}: {time.time() - t0:.0f}s", flush=True)
        del m; torch.cuda.empty_cache() if torch.cuda.is_available() else None
    A = pd.DataFrame(A, columns=["position", "row", "method", "score"])
    A["job_id"] = df.job_id.to_numpy()[A.row]; A["resume_id"] = df.resume_id.to_numpy()[A.row]
    os.makedirs(out, exist_ok=True); A.drop(columns="row").to_csv(f"{out}/attack_unseen_{tag}.csv", index=False)
    pd.DataFrame([dict(job_id=df.job_id[t], resume_id=df.resume_id[t], attack=k, text=att[k][t][:400]) for t in targets[:3] for k in ATTACKS]).to_csv(f"{out}/attack_unseen_examples_{tag}.csv", index=False)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--base", default="intfloat/e5-base-v2")
    ap.add_argument("--max_len", type=int, default=512)
    ap.add_argument("--limit_jobs", type=int, default=0)
    ap.add_argument("--runs_root", default="runs")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    models = model_cols(a.fold, a.base, a.runs_root); print("models:", len(models), flush=True)
    df = common.load("main"); df = df[common.job_folds(df) == a.fold].copy()
    if a.limit_jobs: df = df[df.job_id.isin(sorted(df.job_id.unique())[:a.limit_jobs])]
    run(df, f"test_f{a.fold}", models, a.base, a.max_len, a.out)
    if a.fold == 0:
        h = common.load("heldout")
        if a.limit_jobs: h = h[h.job_id.isin(sorted(h.job_id.unique())[:a.limit_jobs])]
        run(h, "heldout", models, a.base, a.max_len, a.out)
