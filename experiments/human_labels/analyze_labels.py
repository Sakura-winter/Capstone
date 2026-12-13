"""Agreement between human annotators and the LLM judge, and method ranking under human labels.

Usage (from capstone/experiments/human_labels/):
  python analyze_labels.py labels_Sushaant_Verma.csv labels_Harshit_Mehta.csv
Needs: answer_key_DO_NOT_SHARE.csv (this folder) and ../../paper/analysis/scores_compact.csv
"""
import sys, re, numpy as np, pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix, ndcg_score

key = pd.read_csv("answer_key_DO_NOT_SHARE.csv", dtype={"pair_id": str, "job_id": str})
files = sys.argv[1:]
H = {}
for f in files:
    d = pd.read_csv(f, dtype={"pair_id": str})
    name = d.annotator.iloc[0]
    H[name] = d.set_index("pair_id")[["label", "unsure"]]
    print(f"{name}: {d.label.notna().sum()} / {len(d)} labelled, {int(d.unsure.sum())} marked unsure")
df = key.set_index("pair_id")
for n, h in H.items(): df[n] = h.label
names = list(H)
done = df.dropna(subset=names)
print(f"\nPairs labelled by everyone: {len(done)}")

def kappa(a, b): return cohen_kappa_score(a.astype(int), b.astype(int), weights="quadratic")
rows = []
if len(names) >= 2:
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = done[names[i]], done[names[j]]
            rows.append((f"{names[i]} vs {names[j]}", kappa(a, b), (a == b).mean()))
for n in names:
    rows.append((f"{n} vs LLM judge", kappa(done[n], done.relevance), (done[n] == done.relevance).mean()))
done = done.assign(human=np.rint(done[names].mean(axis=1)).astype(int))
rows.append(("Human consensus vs LLM judge", kappa(done.human, done.relevance), (done.human == done.relevance).mean()))
print("\nAgreement (quadratic-weighted Cohen's kappa, exact agreement):")
print(pd.DataFrame(rows, columns=["pair", "kappa_w", "exact"]).round(3).to_string(index=False))
print("\nConfusion: rows = LLM judge (low, med, high), cols = human consensus")
print(confusion_matrix(done.relevance, done.human, labels=[0, 1, 2]))

# ---- do the method rankings hold under human labels?
sc = pd.read_csv("../../paper/analysis/scores_compact.csv", dtype={"pair_id": str})
done = done.join(sc.set_index("pair_id")[["tfidf_score", "minilm_score", "gemma_score", "skill_coverage_extracted", "hybrid_score"]])
def mm(g, c): lo, hi = g[c].min(), g[c].max(); return (g[c] - lo) / (hi - lo) if hi > lo else g[c] * 0
done["tfidf_cov"] = done.groupby("job_id", group_keys=False).apply(lambda g: 0.5 * mm(g, "tfidf_score") + 0.5 * mm(g, "skill_coverage_extracted"))
M = {"TF-IDF": "tfidf_score", "MiniLM": "minilm_score", "EmbeddingGemma 2": "gemma_score", "Skill coverage": "skill_coverage_extracted",
     "Hybrid (Gemma+cov)": "hybrid_score", "TF-IDF + coverage": "tfidf_cov"}
out = []
for lab_name, lab in [("LLM judge", "relevance"), ("Human consensus", "human")]:
    for m, c in M.items():
        v = [ndcg_score(g[lab].to_numpy()[None], g[c].to_numpy()[None], k=5)
             for _, g in done.groupby("job_id") if g[lab].nunique() > 1 and len(g) > 1]
        out.append({"labels": lab_name, "method": m, "nDCG@5": np.mean(v), "jobs": len(v)})
print("\nMethod nDCG@5 on the annotated jobs, under each label source:")
print(pd.DataFrame(out).pivot(index="method", columns="labels", values="nDCG@5").round(3))
done.reset_index().to_csv("human_label_results.csv", index=False)
print("\nSaved human_label_results.csv")
