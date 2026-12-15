"""Contrastive fine-tuning of a bi-encoder for resume ranking (ConFit-v2-style hard negatives).

Variants (--variant):
  standard      : (job, high-fit resume) positives, low-fit resume of the SAME job as hard negative,
                  plus in-batch negatives (MultipleNegativesRankingLoss).
  robust        : as standard, but the hard negative is STUFFED with the job's top TF-IDF terms appended
                  at the END (the original variant; for long resumes the stuffing falls outside the window).
  robust_inside : as robust, but the stuffing is inserted at a random position within the first 200 words,
                  so the encoder always sees it during training.

Usage (laptop RTX 4050, Apple M-series or AWS g5.xlarge):
  python finetune.py --model intfloat/e5-base-v2 --variant standard --seed 1
  python finetune.py --model intfloat/e5-base-v2 --variant robust   --seed 1
Outputs: runs/<name>/model  and  runs/<name>/config.json
"""
import argparse, json, os, random, numpy as np, pandas as pd, torch
from datasets import Dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss
from sentence_transformers.training_args import BatchSamplers
import common

PREFIX = {"intfloat/e5-base-v2": ("query: ", "passage: "), "intfloat/e5-small-v2": ("query: ", "passage: "),
          "Alibaba-NLP/gte-modernbert-base": ("", ""),
          "BAAI/bge-base-en-v1.5": ("Represent this sentence for searching relevant passages: ", "")}

def build_pairs(tr, variant, seed, top_terms):
    """One triplet per high-fit pair. Hard negative = a low-fit resume of the same job if one exists,
    otherwise a low-fit resume from another job in the same domain."""
    rng = random.Random(seed); nprng = np.random.default_rng(seed); rows = []
    lows_by_domain = {d: g.resume_text_clean.tolist() for d, g in tr[tr.relevance == 0].groupby("job_domain")}
    for jid, g in tr.groupby("job_id"):
        pos, neg = g[g.relevance == 2], g[g.relevance == 0]
        if len(pos) == 0: continue
        job, dom = g.job_description.iloc[0], g.job_domain.iloc[0]
        for _, p in pos.iterrows():
            if len(neg): n, src = neg.resume_text_clean.iloc[rng.randrange(len(neg))], "same_job"
            elif lows_by_domain.get(dom): n, src = rng.choice(lows_by_domain[dom]), "same_domain"
            else: continue
            if variant == "robust": n = common.stuff_at(n, top_terms[jid], "append")
            elif variant == "robust_inside": n = common.stuff_at(n, top_terms[jid], "inside", rng=nprng)
            rows.append({"anchor": job, "positive": p.resume_text_clean, "negative": n, "src": src})
    return pd.DataFrame(rows)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="intfloat/e5-base-v2")
    ap.add_argument("--variant", choices=["standard", "robust", "robust_inside"], default="standard")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--max_len", type=int, default=512)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--fold", type=int, default=-1, help="0-4: train on the other 4 folds (5-fold CV over jobs); -1: fixed 70/10/20 split")
    ap.add_argument("--limit_jobs", type=int, default=0, help="debug: use only N training jobs")
    ap.add_argument("--grad_ckpt", action="store_true", help="gradient checkpointing (long max_len)")
    ap.add_argument("--out_root", default="runs")
    a = ap.parse_args()
    torch.manual_seed(a.seed); np.random.seed(a.seed); random.seed(a.seed)
    name = f"{a.model.split('/')[-1]}_{a.variant}_s{a.seed}" + (f"_f{a.fold}" if a.fold >= 0 else "")
    out = os.path.join(a.out_root, name)
    if os.path.exists(os.path.join(out, "model", "config.json")):
        print("exists, skipping", out); return

    df = common.load("main")
    if a.fold >= 0: df["split"] = np.where(common.job_folds(df) == a.fold, "test", "train")
    else: df["split"] = common.job_split(df)
    tr = df[df.split == "train"]
    if a.limit_jobs: tr = tr[tr.job_id.isin(sorted(tr.job_id.unique())[:a.limit_jobs])]
    # top-10 TF-IDF terms per job (fit on training jobs only) for the robust variant
    jobs = tr.drop_duplicates("job_id")
    v = TfidfVectorizer(stop_words="english", max_features=50000, ngram_range=(1, 2), sublinear_tf=True)
    M = v.fit_transform(jobs.job_description); voc = np.array(v.get_feature_names_out())
    top = {j: list(voc[np.argsort(-M[i].toarray().ravel())[:10]]) for i, j in enumerate(jobs.job_id)}

    pairs = build_pairs(tr, a.variant, a.seed, top)
    qp, dp = PREFIX.get(a.model, ("", ""))
    pairs["anchor"] = qp + pairs["anchor"]; pairs["positive"] = dp + pairs["positive"]; pairs["negative"] = dp + pairs["negative"]
    print(f"training triplets: {len(pairs)} from {pairs.anchor.nunique()} jobs; negatives: {pairs.src.value_counts().to_dict()}")

    model = SentenceTransformer(a.model, trust_remote_code=True)
    model.max_seq_length = a.max_len
    use_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    args = SentenceTransformerTrainingArguments(
        output_dir=out, num_train_epochs=a.epochs, per_device_train_batch_size=a.batch,
        learning_rate=a.lr, warmup_steps=0.1, seed=a.seed, bf16=use_bf16,
        fp16=torch.cuda.is_available() and not use_bf16,
        batch_sampler=BatchSamplers.NO_DUPLICATES,   # avoid the same job twice in a batch (false in-batch negatives)
        save_strategy="no", logging_steps=20, report_to="none", gradient_checkpointing=a.grad_ckpt)
    trainer = SentenceTransformerTrainer(model=model, args=args,
                                         train_dataset=Dataset.from_pandas(pairs[["anchor", "positive", "negative"]], preserve_index=False),
                                         loss=MultipleNegativesRankingLoss(model))
    trainer.train()
    model.save(os.path.join(out, "model"))
    json.dump(vars(a) | {"triplets": len(pairs)}, open(os.path.join(out, "config.json"), "w"), indent=2)
    print("saved", out)

if __name__ == "__main__":
    main()
