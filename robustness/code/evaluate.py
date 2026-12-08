"""Evaluate lexical, zero-shot dense and fine-tuned models on the TEST jobs of the main set
and on the held-out set, for accuracy (nDCG@5/MRR/P@5) and robustness (keyword-stuffing attack).

Usage:
  python evaluate.py --models intfloat/e5-base-v2 runs/e5-base-v2_standard_s1/model runs/e5-base-v2_robust_s1/model
Writes results/eval_<set>.csv, results/perjob_<set>.csv, results/attack_<set>.csv
"""
import argparse, os, numpy as np, pandas as pd, torch, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sentence_transformers import SentenceTransformer
import common
from finetune import PREFIX

def tfidf_scores(df, resumes):
    v = TfidfVectorizer(stop_words="english", max_features=50000, ngram_range=(1, 2), sublinear_tf=True)
    J = v.fit_transform(df.job_description.astype(str)); R = v.transform(resumes)
    return np.asarray(R.multiply(J).sum(axis=1)).ravel(), v, J

def bm25_scores(df, resumes):
    cv = CountVectorizer(stop_words="english", token_pattern=r"(?u)\b\w[\w+#.]*\b")
    R = cv.fit_transform(resumes).tocsr(); Q = (cv.transform(df.job_description.astype(str)) > 0).astype(np.float32)
    N = R.shape[0]; dfr = np.asarray((R > 0).sum(0)).ravel(); idf = np.log(1 + (N - dfr + 0.5) / (dfr + 0.5))
    dl = np.asarray(R.sum(1)).ravel(); avg = dl.mean(); C = R.tocoo()
    W = sp.csr_matrix((idf[C.col] * C.data * 2.2 / (C.data + 1.2 * (0.25 + 0.75 * dl[C.row] / avg)), (C.row, C.col)), shape=R.shape)
    return np.asarray(W.multiply(Q).sum(1)).ravel()

def coverage(df, resumes):
    out = []
    for j, r in zip(df.job_description, resumes):
        a = common.skills(j); out.append(len(a & common.skills(r)) / len(a) if a else 0.0)
    return np.array(out)

def minmax(df, col):
    g = df.groupby("job_id")[col]; lo, hi = g.transform("min"), g.transform("max")
    return ((df[col] - lo) / (hi - lo).replace(0, np.nan)).fillna(0)

def dense_scores(model_name, df, resumes, base_name=None):
    qp, dp = PREFIX.get(base_name or model_name, ("", ""))
    kw = {"config_kwargs": {"vision_config": None}} if "embeddinggemma" in model_name else {}
    m = SentenceTransformer(model_name, trust_remote_code=True, **kw); m.max_seq_length = min(m.max_seq_length or 512, 512) if "embeddinggemma" not in model_name else m.max_seq_length
    jobs = df.job_description.astype(str).tolist(); uj = list(dict.fromkeys(jobs))
    ej = dict(zip(uj, m.encode([qp + t for t in uj], batch_size=16, normalize_embeddings=True)))
    er = m.encode([dp + t for t in resumes], batch_size=16, normalize_embeddings=True, show_progress_bar=True)
    s = np.array([float(e @ ej[j]) for e, j in zip(er, jobs)])
    del m; torch.cuda.empty_cache() if torch.cuda.is_available() else None
    return s

def run(df, tag, models, bases):
    os.makedirs("results", exist_ok=True)
    el = common.eligible(df); df = df.reset_index(drop=True)   # score all rows (as in the paper); metrics use eligible jobs only
    resumes = df.resume_text_clean.astype(str).tolist()
    df["TF-IDF"], v, J = tfidf_scores(df, resumes)
    df["BM25"] = bm25_scores(df, resumes); df["Coverage"] = coverage(df, resumes)
    df["TF-IDF+Coverage"] = 0.5 * minmax(df, "TF-IDF") + 0.5 * minmax(df, "Coverage")
    for m, b in zip(models, bases): df[m] = dense_scores(m, df, resumes, b)
    cols = ["TF-IDF", "BM25", "Coverage", "TF-IDF+Coverage"] + models
    summ, perjob = [], {}
    for c in cols:
        s, pj = common.evaluate(df, c); summ.append({"method": c} | s); perjob[c] = pj.ndcg
    pd.DataFrame(summ).to_csv(f"results/eval_{tag}.csv", index=False); pd.DataFrame(perjob).to_csv(f"results/perjob_{tag}.csv")
    print(pd.DataFrame(summ).round(4).to_string(index=False))

    # ---- attack: stuff the lowest-TF-IDF low-fit candidate of each job (>=3 candidates) with the job's top-10 terms x3
    voc = np.array(v.get_feature_names_out()); targets, texts = [], []
    for jid, g in df[df.job_id.isin(el)].groupby("job_id"):
        lows = g[g.relevance == 0]
        if len(g) < 3 or len(lows) == 0: continue
        t = lows["TF-IDF"].idxmin(); row = J[t].toarray().ravel()
        targets.append(t); texts.append(common.stuff(df.at[t, "resume_text_clean"], voc[np.argsort(-row)[:10]]))
    att = df.copy(); stuffed = att.resume_text_clean.astype(str).tolist()
    for t, x in zip(targets, texts): stuffed[t] = x
    R2 = v.transform([stuffed[t] for t in targets]); att.loc[targets, "TF-IDF"] = np.asarray(R2.multiply(J[targets]).sum(1)).ravel()
    att["BM25"] = bm25_scores(att, stuffed); att["Coverage"] = coverage(att, stuffed)
    att["TF-IDF+Coverage"] = 0.5 * minmax(att, "TF-IDF") + 0.5 * minmax(att, "Coverage")
    for m, b in zip(models, bases):   # re-encode only the stuffed resumes
        sub = att.loc[targets]; att.loc[targets, m] = dense_scores(m, sub, [stuffed[t] for t in targets], b)
    res = []
    for c in cols:
        r_before = [df[df.job_id == df.at[t, "job_id"]][c].rank(ascending=False, method="min")[t] for t in targets]
        r_after = [att[att.job_id == att.at[t, "job_id"]][c].rank(ascending=False, method="min")[t] for t in targets]
        res.append({"method": c, "jobs": len(targets), "rank1_before": np.mean(np.array(r_before) <= 1),
                    "rank1_after": np.mean(np.array(r_after) <= 1), "top3_after": np.mean(np.array(r_after) <= 3),
                    "median_rank_after": float(np.median(r_after))})
    pd.DataFrame(res).to_csv(f"results/attack_{tag}.csv", index=False)
    print(pd.DataFrame(res).round(3).to_string(index=False))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=[])
    ap.add_argument("--bases", nargs="*", default=None, help="base model id per --models entry (for query/passage prefixes)")
    ap.add_argument("--sets", nargs="*", default=["test", "heldout"])
    ap.add_argument("--fold", type=int, default=-1, help="evaluate on fold k (must match the --fold used in training)")
    a = ap.parse_args()
    bases = a.bases or [None] * len(a.models)
    if "test" in a.sets:
        df = common.load("main")
        df["split"] = np.where(common.job_folds(df) == a.fold, "test", "train") if a.fold >= 0 else common.job_split(df)
        run(df[df.split == "test"].copy(), "test" + (f"_f{a.fold}" if a.fold >= 0 else ""), a.models, bases)
    if "heldout" in a.sets:
        run(common.load("heldout"), "heldout", a.models, bases)
