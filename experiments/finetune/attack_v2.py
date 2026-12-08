"""Keyword-stuffing attack, version 2 (evaluation only - no training).

Why: the dense models read at most 512 tokens. In the first evaluation the stuffed terms were APPENDED,
so for long resumes they fell beyond token 512 and the dense model never saw them. This script repeats
the attack with the terms in two positions and saves one row per attacked resume:
  append  : resume + terms   (as before)
  prepend : terms + resume   (always inside the 512-token window)

Usage (in the same folder you trained in, so runs/ is there):
  python attack_v2.py --fold 0            # also runs the held-out set when fold is 0
At the end it creates attack_v2_fold<N>.zip -> send that file back.
"""
import argparse, glob, os, zipfile, time, numpy as np, pandas as pd
import common, evaluate as E
from transformers import AutoTokenizer

def attack(df, tag, models, bases, positions=("append", "prepend")):
    el = common.eligible(df); df = df.reset_index(drop=True)
    resumes = df.resume_text_clean.astype(str).tolist()
    df["TF-IDF"], v, J = E.tfidf_scores(df, resumes)
    df["BM25"] = E.bm25_scores(df, resumes); df["Coverage"] = E.coverage(df, resumes)
    df["TF-IDF+Coverage"] = 0.5 * E.minmax(df, "TF-IDF") + 0.5 * E.minmax(df, "Coverage")
    for m, b in zip(models, bases): df[m] = E.dense_scores(m, df, resumes, b)
    cols = ["TF-IDF", "BM25", "Coverage", "TF-IDF+Coverage"] + models
    voc = np.array(v.get_feature_names_out()); targets, terms = [], []
    for jid, g in df[df.job_id.isin(el)].groupby("job_id"):
        lows = g[g.relevance == 0]
        if len(g) < 3 or len(lows) == 0: continue
        t = lows["TF-IDF"].idxmin(); targets.append(t)
        terms.append(list(voc[np.argsort(-J[t].toarray().ravel())[:10]]))
    tok = AutoTokenizer.from_pretrained("intfloat/e5-base-v2")
    ntok = [len(tok("passage: " + resumes[t])["input_ids"]) for t in targets]
    rows = []
    for pos in positions:
        stuffed = list(resumes)
        for t, tr in zip(targets, terms):
            pad = " ".join(tr * 3)
            stuffed[t] = (resumes[t] + " " + pad) if pos == "append" else (pad + " " + resumes[t])
        att = df.copy()
        R2 = v.transform([stuffed[t] for t in targets])
        att.loc[targets, "TF-IDF"] = np.asarray(R2.multiply(J[targets]).sum(1)).ravel()
        att["BM25"] = E.bm25_scores(att, stuffed); att["Coverage"] = E.coverage(att, stuffed)
        att["TF-IDF+Coverage"] = 0.5 * E.minmax(att, "TF-IDF") + 0.5 * E.minmax(att, "Coverage")
        for m, b in zip(models, bases):
            sub = att.loc[targets]; att.loc[targets, m] = E.dense_scores(m, sub, [stuffed[t] for t in targets], b)
        for c in cols:
            for t, n in zip(targets, ntok):
                g0 = df[df.job_id == df.at[t, "job_id"]][c]; g1 = att[att.job_id == att.at[t, "job_id"]][c]
                rows.append({"set": tag, "position": pos, "method": c, "job_id": df.at[t, "job_id"],
                             "resume_id": df.at[t, "resume_id"], "candidates": len(g0), "resume_tokens": n,
                             "rank_before": g0.rank(ascending=False, method="min")[t],
                             "rank_after": g1.rank(ascending=False, method="min")[t]})
    out = pd.DataFrame(rows)
    os.makedirs("results", exist_ok=True); out.to_csv(f"results/attack_v2_{tag}.csv", index=False)
    s = out.assign(top1=out.rank_after <= 1, top3=out.rank_after <= 3, fits=out.resume_tokens + 32 <= 512)
    print(s.groupby(["position", "method"])[["top1", "top3"]].mean().round(3).to_string())
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--fold", type=int, required=True)
    ap.add_argument("--model", default="intfloat/e5-base-v2")
    ap.add_argument("--limit_jobs", type=int, default=0, help="debug only")
    a = ap.parse_args(); t0 = time.time()
    name = a.model.split("/")[-1]
    runs = sorted(glob.glob(f"runs/{name}_*_f{a.fold}/model"))
    if not runs: raise SystemExit(f"No trained models found in runs/{name}_*_f{a.fold}/model - run this in the folder where you trained.")
    models = [a.model] + runs; bases = [a.model] * len(models)
    print("models:", models, flush=True)
    df = common.load("main"); df = df[common.job_folds(df) == a.fold].copy()
    if a.limit_jobs: df = df[df.job_id.isin(sorted(df.job_id.unique())[:a.limit_jobs])]
    attack(df, f"test_f{a.fold}", models, bases)
    if a.fold == 0:
        h = common.load("heldout")
        if a.limit_jobs: h = h[h.job_id.isin(sorted(h.job_id.unique())[:a.limit_jobs])]
        attack(h, "heldout", models, bases)
    z = f"attack_v2_fold{a.fold}.zip"
    with zipfile.ZipFile(z, "w") as f:
        for p in glob.glob("results/attack_v2_*.csv"): f.write(p)
    print(f"\nDONE in {(time.time() - t0) / 60:.0f} min.  Send this file back:  {os.path.abspath(z)}")
