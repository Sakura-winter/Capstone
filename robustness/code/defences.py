"""CPU defences against keyword stuffing (no model weights needed).

D1  Coverage-ctx : a required skill counts only if at least one of its mentions sits in running text,
                   i.e. fewer than K other lexicon skills within +-W words (a bare skill list earns nothing).
D2  Sanitiser    : before scoring, delete 'keyword dumps' = words inside any 12-word window in which at least
                   half of the words are this posting's top terms or skills, or which repeats words heavily.
                   Applied to every resume (clean and attacked), then TF-IDF / BM25 / coverage are recomputed.

Re-creates exactly the attacked texts of evaluate_v3.py (training recipe) and evaluate_unseen.py (unseen attacks),
then writes new score columns / rows in the same formats as the GPU run.
Usage: python defences.py OUTDIR
"""
import os, re, sys, numpy as np, pandas as pd
import common, evaluate as E
from evaluate_unseen import make, ATTACKS

OUT = sys.argv[1] if len(sys.argv) > 1 else "results_defences"
ORIG = os.environ.get("ORIG_RESULTS")   # folder with the GPU run's attack_scores_*.csv (optional)
POSITIONS = ["append", "prepend", "inside"]
FILLER = ["team", "work", "project", "daily", "with", "using", "strong", "client", "role", "good", "across", "various"]

def spread(resume, terms, gap=2):
    """Adaptive attack against the sanitiser: the job's top-10 terms x3, each followed by `gap` filler words,
    so that term density stays below the sanitiser's threshold (1/(gap+1) < 0.5). Prepended."""
    out = []
    for i, t in enumerate(list(terms) * 3):
        out.append(t); out += [FILLER[(i * gap + g) % len(FILLER)] for g in range(gap)]
    return " ".join(out) + " " + str(resume)
WORD = re.compile(r"[a-z0-9][a-z0-9+#./-]*")
SKILL_TOK = set(w for s in common.SKILLS for w in s.split())

def norm(w):
    m = WORD.search(w.lower()); return m.group(0).strip("./-") if m else ""

# ---------- D1: skill coverage counted only in context ----------
def skills_in_context(text, W=5, K=3):
    words = str(text).split(); low = [norm(w) for w in words]
    hits = []                                           # (position, skill)
    idx = {}
    for i, w in enumerate(low): idx.setdefault(w, []).append(i)
    for s in common.SKILLS:
        parts = s.split(); n = len(parts)
        for i in idx.get(parts[0], []):
            if low[i:i + n] == parts: hits.append((i, s))
    found = set()
    for p, s in hits:
        others = sum(1 for q, t in hits if t != s and abs(q - p) <= W)
        if others < K: found.add(s)
    return found

def coverage_ctx(job, text):
    a = common.skills(job)
    return len(a & skills_in_context(text)) / len(a) if a else 0.0

# ---------- D2: keyword-dump sanitiser ----------
def job_terms(job, v, Jrow, k=30):
    voc = v.get_feature_names_out(); top = voc[np.argsort(-Jrow.toarray().ravel())[:k]]
    T = set(w for t in top for w in t.split())
    for s in common.skills(job): T |= set(s.split())
    return T

def sanitise(text, T, win=12, frac=0.5, rep=3):
    words = str(text).split(); low = [norm(w) for w in words]; n = len(words)
    if n < win: return text
    bad = np.zeros(n, bool)
    hit = np.array([w in T for w in low], float); cs = np.concatenate([[0], np.cumsum(hit)])
    from collections import Counter
    c = Counter(low[:win]); nrep = sum(1 for x in c.values() if x >= rep)
    for i in range(n - win + 1):
        if i > 0:                                         # slide the window by one word
            o, w = low[i - 1], low[i + win - 1]
            if c[o] == rep: nrep -= 1
            c[o] -= 1
            c[w] += 1
            if c[w] == rep: nrep += 1
        dense = (cs[i + win] - cs[i]) / win >= frac
        if dense or nrep >= 2: bad[i:i + win] = True       # dense in job terms, or >=2 words repeated >=3x
    return " ".join(w for w, b in zip(words, bad) if not b)

def run(df, tag):
    el = common.eligible(df); df = df.reset_index(drop=True)
    resumes = df.resume_text_clean.astype(str).tolist(); jobs = df.job_description.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, resumes)
    voc = np.array(v.get_feature_names_out())
    targets, terms = common.attack_targets(df, J, voc, el)
    if ORIG:   # use exactly the GPU run's targets (CPU float differences can break TF-IDF ties differently)
        o = pd.read_csv(f"{ORIG}/attack_scores_{tag}.csv", dtype=str)[["job_id", "resume_id"]].drop_duplicates()
        key = {(j, r): i for i, (j, r) in enumerate(zip(df.job_id.astype(str), df.resume_id.astype(str)))}
        targets = [key[(j, r)] for j, r in zip(o.job_id, o.resume_id)]
        terms = [list(voc[np.argsort(-J[t].toarray().ravel())[:10]]) for t in targets]
    rng = np.random.default_rng(0)
    att = {p: {t: common.stuff_at(resumes[t], tr, p, rng=rng) for t, tr in zip(targets, terms)} for p in POSITIONS}
    top20 = {t: list(voc[np.argsort(-J[t].toarray().ravel())[:20]]) for t in targets}
    for k in ATTACKS: att[k] = {t: make(resumes[t], jobs[t], top20[t], k) for t in targets}
    att["spread"] = {t: spread(resumes[t], tr) for t, tr in zip(targets, terms)}
    T = [job_terms(jobs[i], v, J[i]) for i in range(len(df))]

    # clean scores with defences
    san = [sanitise(r, T[i]) for i, r in enumerate(resumes)]
    S = pd.DataFrame({"job_id": df.job_id, "resume_id": df.resume_id, "relevance": df.relevance})
    S["Coverage-ctx"] = [coverage_ctx(j, r) for j, r in zip(jobs, resumes)]
    S["TF-IDF-san"] = np.asarray(v.transform(san).multiply(J).sum(1)).ravel()
    S["BM25-san"] = E.bm25_scores(df, san)
    S["Coverage-san"] = E.coverage(df, san)
    S["removed_frac"] = [1 - len(s.split()) / max(1, len(r.split())) for s, r in zip(san, resumes)]

    A = []
    for k, texts in att.items():
        st = list(san)
        for t in targets: st[t] = sanitise(texts[t], T[t])
        tf = np.asarray(v.transform([st[t] for t in targets]).multiply(J[targets]).sum(1)).ravel()
        bm = E.bm25_scores(df, st)[targets]; cs = E.coverage(df.loc[targets], [st[t] for t in targets])
        cx = [coverage_ctx(jobs[t], texts[t]) for t in targets]
        if k == "spread":   # raw lexical scores of the new attack (no sanitiser), with the original collection
            st0 = list(resumes)
            for t in targets: st0[t] = texts[t]
            tf0 = np.asarray(v.transform([st0[t] for t in targets]).multiply(J[targets]).sum(1)).ravel()
            bm0 = E.bm25_scores(df, st0)[targets]; cv0 = E.coverage(df.loc[targets], [st0[t] for t in targets])
            for i, t in enumerate(targets):
                A += [dict(position=k, row=t, method=m, score=s_) for m, s_ in (("TF-IDF", tf0[i]), ("BM25", bm0[i]), ("Coverage", cv0[i]))]
        rem = [1 - len(st[t].split()) / max(1, len(texts[t].split())) for t in targets]
        for i, t in enumerate(targets):
            A += [dict(position=k, row=t, method=m, score=s) for m, s in
                  (("Coverage-ctx", cx[i]), ("TF-IDF-san", tf[i]), ("BM25-san", bm[i]), ("Coverage-san", cs[i]), ("removed_frac", rem[i]))]
    A = pd.DataFrame(A); A["job_id"] = df.job_id.to_numpy()[A.row]; A["resume_id"] = df.resume_id.to_numpy()[A.row]
    os.makedirs(OUT, exist_ok=True)
    S.to_csv(f"{OUT}/defence_scores_{tag}.csv", index=False); A.drop(columns="row").to_csv(f"{OUT}/defence_attack_{tag}.csv", index=False)
    print(tag, len(df), "targets", len(targets), "mean removed clean %.3f" % S.removed_frac.mean(), flush=True)

if __name__ == "__main__":
    only = sys.argv[2] if len(sys.argv) > 2 else None
    main = common.load("main"); f = common.job_folds(main)
    for k in range(5):
        if only and only != f"test_f{k}": continue
        run(main[f == k].copy(), f"test_f{k}")
    if not only or only == "heldout": run(common.load("heldout"), "heldout")
