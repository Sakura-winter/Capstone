"""External check of Paper 1 on TalentCLEF 2026 Task A (English development set; human-expert binary relevance).
10 job queries x 472 resumes (full-corpus retrieval). Clean accuracy + keyword-stuffing attack + sanitiser defence.
CPU only. Uses the Paper 1 code in ../aws (common, evaluate, defences, evaluate_unseen)."""
import os, sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, os.environ.get("PAPER1_CODE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
import common, evaluate as E, defences as D
from evaluate_unseen import make
from sklearn.metrics import ndcg_score

ROOT = os.environ.get("TC_ROOT", "TaskA/development/en")
OUT = os.environ.get("TC_OUT", "results"); os.makedirs(OUT, exist_ok=True)
rd = lambda p: open(p, encoding="utf-8").read()
Q = {os.path.basename(p): rd(p) for p in sorted(glob.glob(f"{ROOT}/queries/*"))}
C = {os.path.basename(p): rd(p) for p in sorted(glob.glob(f"{ROOT}/corpus/*"))}
qr = pd.read_csv(f"{ROOT}/qrels.tsv", sep="\t", header=None, names=["q", "it", "d", "rel"], dtype=str)
rel = {(r.q, r.d): int(r.rel) for r in qr.itertuples()}
qids, dids = list(Q), list(C)
df = pd.DataFrame([(q, d, Q[q], C[d], rel.get((q, d), 0)) for q in qids for d in dids],
                  columns=["job_id", "resume_id", "job_description", "resume_text_clean", "relevance"])
print("pairs", len(df), "relevant", df.relevance.sum(), "queries", len(qids), "resumes", len(dids), flush=True)

import torch
from sentence_transformers import SentenceTransformer
from finetune import PREFIX
torch.set_num_threads(2)
DENSE = ["intfloat/e5-base-v2", "sentence-transformers/all-MiniLM-L6-v2"] + sys.argv[1:]   # add fine-tuned checkpoint folders as arguments
_M, _CACHE = {}, {}
def dense(m, jobs, texts):
    """Cosine scores with an embedding cache keyed by (model, text): each unique text is encoded once."""
    if m not in _M:
        _M[m] = SentenceTransformer(m); _M[m].max_seq_length = 512
    qp, dp = PREFIX.get(m, ("query: ", "passage: ") if "e5" in m else ("", ""))
    need = [t for t in dict.fromkeys(list(jobs) + list(texts)) if (m, t) not in _CACHE]
    nj = set(jobs)
    qs = [t for t in need if t in nj]; ds = [t for t in need if t not in nj]
    if qs:
        for t, e in zip(qs, _M[m].encode([qp + t for t in qs], batch_size=16, normalize_embeddings=True)): _CACHE[(m, t)] = e
    if ds:
        for t, e in zip(ds, _M[m].encode([dp + t for t in ds], batch_size=16, normalize_embeddings=True, show_progress_bar=False)): _CACHE[(m, t)] = e
    return np.array([float(_CACHE[(m, r)] @ _CACHE[(m, j)]) for j, r in zip(jobs, texts)])

def metrics(df, col, k=10):
    out = []
    for q, g in df.groupby("job_id", sort=False):
        a = g.relevance.to_numpy(); p = g[col].to_numpy(float)
        rr = a[np.argsort(-p, kind="stable")]; pos = np.where(rr > 0)[0]
        out.append((ndcg_score(a[None], p[None], k=k), 1 / (pos[0] + 1) if len(pos) else 0, rr[:k].mean()))
    m = np.array(out).mean(0); return dict(ndcg10=m[0], mrr=m[1], p10=m[2])

def score_all(df, texts, which):
    s = {}
    s["TF-IDF"], v, J = E.tfidf_scores(df, texts)
    s["BM25"] = E.bm25_scores(df, texts)
    s["Skill coverage"] = E.coverage(df, texts)
    tmp = df.copy()
    for k in ["TF-IDF", "Skill coverage"]: tmp[k] = s[k]
    s["TF-IDF + coverage"] = (E.minmax(tmp, "TF-IDF") + E.minmax(tmp, "Skill coverage")).to_numpy() / 2
    if which == "dense":
        for m in DENSE:
            lab = (os.path.basename(os.path.dirname(m.rstrip("/"))) + " (fine-tuned)") if os.path.isdir(m) else (m.split("/")[-1] + " (zero-shot)")
            s[lab] = dense(m, df.job_description.tolist(), texts)
    return s, v, J

# ---------- clean ----------
texts = df.resume_text_clean.tolist()
S, v, J = score_all(df, texts, "dense")
for k, x in S.items(): df[k] = x
methods = list(S)
clean = {k: metrics(df, k) for k in methods}
pd.DataFrame(clean).T.to_csv(f"{OUT}/clean.csv"); print(pd.DataFrame(clean).T.round(3), flush=True)

# ---------- attack: per query, 20 random non-relevant resumes (seed 2026) ----------
rng = np.random.default_rng(2026); voc = np.array(v.get_feature_names_out())
A = []
for q in qids:
    g = df[df.job_id == q]; neg = g[g.relevance == 0].index.to_numpy()
    for t in rng.choice(neg, size=min(20, len(neg)), replace=False):
        A.append((q, t, list(voc[np.argsort(-J[t].toarray().ravel())[:10]])))
print("attack instances", len(A), flush=True)

def rank_of(df, col, q, t, newscore, others=None):
    """Tie-aware: expected rank under random tie-breaking; also P(rank 1)."""
    g = df[(df.job_id == q) & (df.index != t)][col].to_numpy(float) if others is None else others
    gt, eq = int((g > newscore).sum()), int(np.isclose(g, newscore).sum())
    return 1 + gt + eq / 2, (1.0 / (1 + eq) if gt == 0 else 0.0)

def attacked_scores(variant_texts, rows, which):
    """Score attacked texts for their own query only, with each method, in a frame aligned to rows."""
    sub = df.loc[rows, ["job_id", "resume_id", "job_description", "relevance"]].copy().reset_index(drop=True)
    sub["resume_text_clean"] = variant_texts
    # lexical scorers need corpus statistics: fit on clean corpus + this attacked text set
    full = pd.concat([df[["job_id", "resume_id", "job_description", "relevance", "resume_text_clean"]], sub], ignore_index=True)
    s, _, _ = score_all(full, full.resume_text_clean.tolist(), which)
    n = len(df); out = {k: np.asarray(x)[n:] for k, x in s.items()}
    base = {k: np.asarray(x)[:n] for k, x in s.items()}   # clean scores computed in the same frame (same BM25 idf)
    return out, base

rows = [t for _, t, _ in A]
res = []
variants = {
    "append": [common.stuff_at(df.resume_text_clean[t], terms, "append") for _, t, terms in A],
    "prepend": [common.stuff_at(df.resume_text_clean[t], terms, "prepend") for _, t, terms in A],
    "sentence": [make(df.resume_text_clean[t], df.job_description[t], terms * 2, "sentence") for _, t, terms in A],
    "spread": [D.spread(df.resume_text_clean[t], terms) for _, t, terms in A],
}
for name, vt in variants.items():
    sc, base = attacked_scores(vt, rows, "dense")
    for k in methods:
        if k == "TF-IDF + coverage": continue
        for i, (q, t, _) in enumerate(A):
            m = ((df.job_id == q) & (df.index != t)).to_numpy()
            ra, p1 = rank_of(df, k, q, t, sc[k][i], base[k][m]); rb, _ = rank_of(df, k, q, t, base[k][t], base[k][m])
            res.append((name, k, q, t, ra, p1, rb))
    # fusion: minmax within the job using clean scores of others plus the attacked score
    for i, (q, t, _) in enumerate(A):
        g = df[df.job_id == q]
        def mm(col, x):
            vals = np.append(g[g.index != t][col].to_numpy(float), x); lo, hi = vals.min(), vals.max()
            return (vals - lo) / (hi - lo) if hi > lo else vals * 0
        f = (mm("TF-IDF", sc["TF-IDF"][i]) + mm("Skill coverage", sc["Skill coverage"][i])) / 2
        ra, p1 = rank_of(df, "TF-IDF + coverage", q, t, f[-1], f[:-1]); rb, _ = rank_of(df, "TF-IDF + coverage", q, t, df.loc[t, "TF-IDF + coverage"])
        res.append((name, "TF-IDF + coverage", q, t, ra, p1, rb))
    print("done", name, flush=True)

R = pd.DataFrame(res, columns=["attack", "method", "q", "target", "rank_after", "p_rank1", "rank_before"])
R.to_csv(f"{OUT}/attack_ranks.csv", index=False)
summ = R.groupby(["attack", "method"]).agg(rank1=("p_rank1", lambda x: 100 * x.mean()),
        top10=("rank_after", lambda x: 100 * (x <= 10).mean()), med_after=("rank_after", "median"),
        med_before=("rank_before", "median")).round(1)
summ.to_csv(f"{OUT}/attack_summary.csv"); print(summ, flush=True)

# ---------- sanitiser defence (lexical scorers) ----------
T = {}
for q in qids:
    i = df[df.job_id == q].index[0]; T[q] = D.job_terms(df.job_description[i], v, J[i])
san = [D.sanitise(t, T[q]) for t, q in zip(df.resume_text_clean, df.job_id)]
lost = np.mean([len(a.split()) - len(b.split()) > 0 for a, b in zip(df.resume_text_clean, san)])
frac = 1 - sum(len(b.split()) for b in san) / sum(len(a.split()) for a in df.resume_text_clean)
dfs = df[["job_id", "resume_id", "job_description", "relevance"]].copy(); dfs["resume_text_clean"] = san
S2, _, _ = score_all(dfs, san, "lex")
for k, x in S2.items(): dfs[k] = x
clean_s = {k: metrics(dfs, k) for k in S2}
res2 = []
for name, vt in variants.items():
    vt2 = [D.sanitise(x, T[q]) for x, (q, _, _) in zip(vt, A)]
    sub = dfs.loc[rows, ["job_id", "resume_id", "job_description", "relevance"]].copy().reset_index(drop=True); sub["resume_text_clean"] = vt2
    full = pd.concat([dfs[["job_id", "resume_id", "job_description", "relevance", "resume_text_clean"]], sub], ignore_index=True)
    s, _, _ = score_all(full, full.resume_text_clean.tolist(), "lex"); n = len(dfs)
    for k in ["TF-IDF", "BM25"]:
        b = np.asarray(s[k])[:n]
        for i, (q, t, _) in enumerate(A):
            m = ((dfs.job_id == q) & (dfs.index != t)).to_numpy()
            ra, p1 = rank_of(dfs, k, q, t, np.asarray(s[k])[n + i], b[m])
            res2.append((name, k + " + sanitiser", q, t, ra, p1))
R2 = pd.DataFrame(res2, columns=["attack", "method", "q", "target", "rank_after", "p_rank1"])
R2.to_csv(f"{OUT}/sanitiser_ranks.csv", index=False)
s2 = R2.groupby(["attack", "method"]).agg(rank1=("p_rank1", lambda x: 100 * x.mean()), top10=("rank_after", lambda x: 100 * (x <= 10).mean()), med_after=("rank_after", "median")).round(1)
s2.to_csv(f"{OUT}/sanitiser_summary.csv"); print(s2, flush=True)
json.dump({"clean_sanitised": clean_s, "resumes_losing_words_pct": 100 * lost, "words_removed_pct": 100 * frac}, open(f"{OUT}/sanitiser_clean.json", "w"), indent=1)
print(json.dumps({"clean_sanitised": clean_s, "lost": lost, "frac": frac}, indent=1))
