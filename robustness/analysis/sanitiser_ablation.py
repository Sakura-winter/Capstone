"""Sanitiser ablation (CPU), main set, 5 test folds (TF-IDF fitted per fold as in the paper).
Variants: none | exact-duplicate removal | repetition rule only | density (window) rule only | full sanitiser.
Reports: clean nDCG@5 (TF-IDF, BM25), rank-1 attack success (recipe + 4 unseen + spread; ties count for the attacker),
share of clean resumes losing >=1 word, share of words removed, by resume-length quartile, and share of removed words
that are lexicon skills."""
import os, sys, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))
import common, evaluate as E
from evaluate_unseen import make, ATTACKS
from defences import sanitise, job_terms, spread, norm
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as SW

def dedup(text, T=None):
    seen = set(); out = []
    for w in str(text).split():
        k = norm(w)
        if k and k not in SW and k in seen: continue
        seen.add(k); out.append(w)
    return " ".join(out)
V = {"none": lambda r, T: r, "exact-dup": dedup,
     "repetition only": lambda r, T: sanitise(r, T, frac=2.0),        # density test can never fire
     "density only": lambda r, T: sanitise(r, T, rep=10**6),          # repetition test can never fire
     "full sanitiser": lambda r, T: sanitise(r, T)}
LEX = set(w for s in common.SKILLS for w in s.split()) if hasattr(common, "SKILLS") else None

main = common.load("main"); folds = common.job_folds(main); rows = []; att_rows = []; rem_rows = []
for f in range(5):
    df = main[folds == f].reset_index(drop=True); el = common.eligible(df)
    R = df.resume_text_clean.astype(str).tolist(); Jt = df.job_description.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, R); voc = np.array(v.get_feature_names_out())
    targets, terms = common.attack_targets(df, J, voc, el)
    top20 = {t: list(voc[np.argsort(-J[t].toarray().ravel())[:20]]) for t in targets}
    att = {"recipe": {t: common.stuff_at(R[t], tr, "prepend") for t, tr in zip(targets, terms)}}
    for k in ATTACKS: att[k] = {t: make(R[t], Jt[t], top20[t], k) for t in targets}
    att["spread"] = {t: spread(R[t], tr) for t, tr in zip(targets, terms)}
    T = [job_terms(Jt[i], v, J[i]) for i in range(len(df))]
    for name, fn in V.items():
        san = [fn(r, T[i]) for i, r in enumerate(R)]
        d = df[["job_id", "resume_id", "relevance"]].copy()
        d["TF-IDF"] = np.asarray(v.transform(san).multiply(J).sum(1)).ravel(); d["BM25"] = E.bm25_scores(df, san)
        for m in ["TF-IDF", "BM25"]:
            rows.append(dict(fold=f, variant=name, method=m, **{k: val for k, val in common.evaluate(d, m)[0].items() if k != "jobs"}))
        nw = np.array([len(r.split()) for r in R]); ns = np.array([len(s.split()) for s in san])
        for i in range(len(R)):
            rem_rows.append(dict(fold=f, variant=name, words=nw[i], removed=nw[i] - ns[i]))
        for k, texts in att.items():
            st = list(san)
            for t in targets: st[t] = fn(texts[t], T[t])
            tf = np.asarray(v.transform([st[t] for t in targets]).multiply(J[targets]).sum(1)).ravel()
            bm = E.bm25_scores(df, st)[targets]
            for m, sc in (("TF-IDF", tf), ("BM25", bm)):
                for t, s in zip(targets, sc):
                    others = d[(d.job_id == df.job_id[t]) & (d.index != t)][m].to_numpy()
                    att_rows.append(dict(fold=f, variant=name, method=m, attack=k, rank1=float((others <= s).all())))
    print("fold", f, "jobs", len(el), "targets", len(targets), flush=True)

C = pd.DataFrame(rows).groupby(["variant", "method"]).mean(numeric_only=True)[["ndcg"]].unstack()
A = pd.DataFrame(att_rows).groupby(["variant", "method", "attack"]).rank1.mean().mul(100).unstack()
RM = pd.DataFrame(rem_rows); RM["q"] = RM.groupby(["fold", "variant"]).words.transform(lambda x: pd.qcut(x, 4, labels=["Q1 short", "Q2", "Q3", "Q4 long"]))
loss = RM.groupby("variant").apply(lambda g: pd.Series({"resumes_losing_words_%": 100 * (g.removed > 0).mean(), "words_removed_%": 100 * g.removed.sum() / g.words.sum()}))
byq = RM.assign(lost=RM.removed > 0).groupby(["variant", "q"], observed=True).lost.mean().mul(100).unstack()
pd.set_option("display.width", 220)
print("\nCLEAN nDCG@5\n", C.round(4)); print("\nATTACK rank-1 %\n", A.round(1)); print("\nREMOVAL\n", loss.round(2)); print("\nresumes losing words by length quartile (%)\n", byq.round(1))
OUT = os.path.join(HERE, "..", "results", "analysis")
C.to_csv(os.path.join(OUT, "ablation_clean.csv")); A.to_csv(os.path.join(OUT, "ablation_attack.csv")); loss.to_csv(os.path.join(OUT, "ablation_removal.csv")); byq.to_csv(os.path.join(OUT, "ablation_by_length.csv"))
