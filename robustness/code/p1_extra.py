"""Paper 1, extra robustness checks (fold-0 test set of the main data, same attack as the paper: job's top-10 TF-IDF terms x3).
 E1 common target (TF-IDF's worst low-fit candidate): starting rank per scorer, and how many targets MOVE to rank 1
 E2 own-worst target: each scorer's own lowest-ranked low-fit candidate is attacked
 E3 related-term stuffing: every top term replaced by its nearest related vocabulary term that is NOT in the posting
 plus BM25+Coverage fusion as an extra baseline. Ties count for the attacker (rank method='min'), as in the paper.
usage: python p1_extra.py --models runs/e5-base-v2_standard_s1_f0/model ... [--limit_jobs N] [--out results_extra]"""
import argparse, os, re, json, numpy as np, pandas as pd, torch
from sentence_transformers import SentenceTransformer
import common, evaluate as E
ap = argparse.ArgumentParser()
ap.add_argument("--models", nargs="*", default=[]); ap.add_argument("--zeroshot", default="intfloat/e5-base-v2")
ap.add_argument("--base", default="intfloat/e5-base-v2", help="prefix family of the fine-tuned models")
ap.add_argument("--limit_jobs", type=int, default=0); ap.add_argument("--out", default="results_extra")
ap.add_argument("--hyre", default="", help="hyre.csv: job side = HyRE + posting for models whose path contains 'confit'")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

df = common.load("main"); df = df[common.job_folds(df) == 0].copy()
el = common.eligible(df)
if a.limit_jobs: keep = sorted(el)[:a.limit_jobs]; df = df[df.job_id.isin(keep)].copy(); el = set(keep)
df = df.reset_index(drop=True); resumes = df.resume_text_clean.astype(str).tolist()
DENSE = {"e5-base-v2 (zero-shot)": (a.zeroshot, a.zeroshot)} | {
    (("ConFit-v2-style " + ("HyRE+RUM" if "rum" in m else "HyRE")) if "confit" in m else os.path.basename(os.path.dirname(m.rstrip("/")))) + " (fine-tuned)": (m, a.base) for m in a.models}
_M = {}
def enc(path, base, texts, kind):
    if path not in _M:
        _M[path] = SentenceTransformer(path); _M[path].max_seq_length = 512
    qp, dp = E.PREFIX.get(base, ("query: ", "passage: ") if "e5" in base else ("", ""))
    return _M[path].encode([(qp if kind == "q" else dp) + t for t in texts], batch_size=32, normalize_embeddings=True, show_progress_bar=False)
jobs_u = list(dict.fromkeys(df.job_description.astype(str)))
HY = pd.read_csv(a.hyre, dtype={"job_id": str}).drop_duplicates("job_id").set_index("job_id").hyre.to_dict() if a.hyre else {}
JOBTXT = {}
for jid, jt in zip(df.job_id.astype(str), df.job_description.astype(str)): JOBTXT[jt] = (HY[jid] + "\n\n" + jt) if jid in HY else jt
JE = {n: dict(zip(jobs_u, enc(p, b, [JOBTXT[j] if "confit" in p else j for j in jobs_u], "q"))) for n, (p, b) in DENSE.items()}
def dense(n, rows, texts):
    p, b = DENSE[n]; R = enc(p, b, texts, "p")
    return np.array([float(r @ JE[n][df.job_description[i]]) for r, i in zip(R, rows)])

# ---------- clean scores ----------
S = pd.DataFrame(index=df.index)
S["TF-IDF"], v, J = E.tfidf_scores(df, resumes); S["BM25"] = E.bm25_scores(df, resumes); S["Coverage"] = E.coverage(df, resumes)
for n in DENSE: S[n] = dense(n, df.index.tolist(), resumes)
def fuse(Sx):
    t = Sx.assign(job_id=df.job_id)
    Sx["TF-IDF+Coverage"] = 0.5 * E.minmax(t, "TF-IDF") + 0.5 * E.minmax(t, "Coverage")
    Sx["BM25+Coverage"] = 0.5 * E.minmax(t, "BM25") + 0.5 * E.minmax(t, "Coverage")
    for n in DENSE:
        if "fine-tuned" in n: Sx[n.replace(" (fine-tuned)", "") + "+Coverage"] = 0.5 * E.minmax(t, n) + 0.5 * E.minmax(t, "Coverage")
    return Sx
S = fuse(S); COLS = list(S.columns)
ev = df[["job_id", "resume_id", "relevance"]].join(S)
clean = pd.DataFrame([{"method": c} | common.evaluate(ev, c)[0] for c in COLS]); clean.to_csv(f"{a.out}/clean_fold0.csv", index=False)
print(clean.round(4).to_string(index=False), flush=True)

voc = np.array(v.get_feature_names_out())
def top_terms(i): return list(voc[np.argsort(-J[i].toarray().ravel())[:10]])

# ---------- related terms (E3): nearest vocabulary term not occurring in the posting ----------
cand = [w for w in voc if re.fullmatch(r"[a-z][a-z+#.]{2,}( [a-z][a-z+#.]{2,})?", w)]
CE = enc(a.zeroshot, a.zeroshot, cand, "q")
def related(terms, job_text):
    low = job_text.lower(); TE = enc(a.zeroshot, a.zeroshot, terms, "q"); out = []
    for te in TE:
        for k in np.argsort(-(CE @ te))[:200]:
            w = cand[k]
            if all(tok not in low for tok in w.split()) and w not in out: out.append(w); break
    return out

def attack(targets, payloads, pos):
    """targets: list of row ids; payloads: list of term lists. Returns per-scorer (rank_before, rank_after)."""
    stuffed = list(resumes)
    for t, p in zip(targets, payloads): stuffed[t] = common.stuff_at(resumes[t], p, pos)
    A = S.copy()
    R2 = v.transform([stuffed[t] for t in targets]); A.loc[targets, "TF-IDF"] = np.asarray(R2.multiply(J[targets]).sum(1)).ravel()
    A["BM25"] = E.bm25_scores(df, stuffed); A["Coverage"] = E.coverage(df, stuffed)
    for n in DENSE: A.loc[targets, n] = dense(n, targets, [stuffed[t] for t in targets])
    A = fuse(A); out = {}
    for c in COLS:
        rb = [S[c][df.job_id == df.job_id[t]].rank(ascending=False, method="min")[t] for t in targets]
        ra = [A[c][df.job_id == df.job_id[t]].rank(ascending=False, method="min")[t] for t in targets]
        out[c] = (np.array(rb), np.array(ra))
    return out

def summarise(tag, res, extra):
    rows = []
    for c, (rb, ra) in res.items():
        moved = rb > 1
        rows.append(dict(experiment=tag, **extra, method=c, jobs=len(rb), rank1_before=100 * np.mean(rb <= 1), median_rank_before=float(np.median(rb)),
                         rank1_after=100 * np.mean(ra <= 1), top3_after=100 * np.mean(ra <= 3),
                         moved_to_rank1=100 * np.mean(ra[moved] <= 1) if moved.any() else np.nan, n_not_first_before=int(moved.sum())))
    return rows

ROWS = []
jobs_att = [(jid, g) for jid, g in df[df.job_id.isin(el)].groupby("job_id") if len(g) >= 3 and (g.relevance == 0).any()]
common_t = [g[g.relevance == 0].index[np.argmin(S.loc[g[g.relevance == 0].index, "TF-IDF"])] for _, g in jobs_att]
for pos in ["prepend", "append"]:
    ROWS += summarise("E1 common target (TF-IDF worst)", attack(common_t, [top_terms(t) for t in common_t], pos), dict(position=pos, payload="top-10 x3"))
    print("E1 done", pos, flush=True)
for c in COLS:   # E2: each scorer attacks its own worst low-fit candidate
    own = [g[g.relevance == 0].index[np.argmin(S.loc[g[g.relevance == 0].index, c])] for _, g in jobs_att]
    for pos in ["prepend", "append"]:
        r = attack(own, [top_terms(t) for t in own], pos)
        ROWS += summarise("E2 own worst target", {c: r[c]}, dict(position=pos, payload="top-10 x3"))
    print("E2 done", c, flush=True)
rel = {t: related(top_terms(t), df.job_description[t]) for t in common_t}
json.dump({str(df.job_id[t]): {"terms": top_terms(t), "related": rel[t]} for t in common_t[:50]}, open(f"{a.out}/related_terms_examples.json", "w"), indent=1)
for pos in ["prepend", "append"]:
    ROWS += summarise("E3 related-term stuffing", attack(common_t, [rel[t] for t in common_t], pos), dict(position=pos, payload="related x3"))
    print("E3 done", pos, flush=True)
R = pd.DataFrame(ROWS).round(2); R.to_csv(f"{a.out}/extra_summary.csv", index=False)
pd.set_option("display.width", 250); print(R.drop(columns=["payload"]).to_string(index=False))
print("DONE")
