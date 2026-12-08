# Fine-tuning experiments (Paper 1, Q1/Q2 version)

Goal: test whether a fine-tuned bi-encoder (ConFit v2-style hard negatives) closes the gap to TF-IDF,
and whether training with **keyword-stuffed hard negatives** ("robust" variant) makes it resistant to stuffing
without losing accuracy.

## Setup
```bash
python -m venv .venv-ft && source .venv-ft/bin/activate
pip install torch sentence-transformers datasets accelerate scikit-learn pandas scipy huggingface_hub
```
Data is downloaded automatically from Hugging Face (`anatiagent/resume-posting-pairs`).

## Quick smoke test (CPU or laptop, ~2 min)
```bash
python finetune.py --model intfloat/e5-small-v2 --variant robust --fold 0 --epochs 1 --batch 4 --max_len 128 --limit_jobs 20
python evaluate.py --sets heldout --models runs/e5-small-v2_robust_s1_f0/model --bases intfloat/e5-small-v2
```

## Full run
```bash
MODEL=intfloat/e5-base-v2 BATCH=8  ./run_all.sh    # RTX 4050 (6 GB)
MODEL=intfloat/e5-base-v2 BATCH=32 ./run_all.sh    # AWS g5.xlarge (A10G 24 GB)
```
30 training runs (5 folds x 2 variants x 3 seeds). Results go to `results/`:
`eval_test_f*.csv`, `perjob_test_f*.csv`, `attack_test_f*.csv`, and the same for `heldout`.
Copy the whole `results/` folder back into the repo when done.

## Design notes
- Splits are by **job**, so no job description is seen in training and test (prevents leakage).
- 5-fold CV means every one of the 1,552 eligible jobs is evaluated exactly once on a model that never saw it.
- Hard negative = low-fit resume of the same job, else a low-fit resume from the same domain.
- Robust variant: the hard negative is stuffed with the job's top-10 TF-IDF terms x3 (same attack as the paper).
- Attack evaluation: stuff the worst low-fit candidate per job and measure how often it reaches rank 1 / top 3.
