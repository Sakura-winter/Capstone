# Robustness experiments (Paper 1 and Paper 3)

This folder holds everything needed to reproduce Paper 1 and the main Qwen2.5-7B-Instruct run of Paper 3 (the rest of Paper 3 is in [`../paper3/`](../paper3/)).

```
robustness/
├── code/                 GPU pipeline (run on one NVIDIA GPU, e.g. AWS g5.xlarge)
│   ├── common.py         data loading (Hugging Face), job folds, TF-IDF/BM25/coverage, skill lexicon, attacks
│   ├── finetune.py       fine-tunes e5-base-v2 (standard / robust / robust_inside)
│   ├── evaluate_v3.py    scores every method on its test fold (+ held-out), clean and stuffed
│   ├── evaluate_unseen.py  four attacks never seen in training (once10, top20, skills, sentence)
│   ├── llm_screen.py     Qwen2.5-7B-Instruct as a screener (Paper 3), resumable
│   ├── p1_extra.py       fold-0 robustness checks: own-worst target, related-term stuffing, starting ranks
│   ├── confit_lite.py    ConFit v2-style baseline (hypothetical resumes + runner-up hard negatives)
│   ├── run_tc.sh, run_confit.sh   GPU runs for the extra checks (fold 0, seed 1)
│   ├── tc_eval/talentclef_eval.py TalentCLEF 2026 Task A check (data from Zenodo, see main README)
│   ├── run_aws.sh        full pipeline: setup → train (45 models) → eval → llm; stops the machine at the end
│   ├── run_unseen.sh     unseen-attack evaluation (~15 min after training)
│   ├── smoke_test.sh     5-minute end-to-end check before the long run
│   ├── evaluate.py       earlier evaluation script (kept for history)
│   ├── requirements.txt  pinned versions
│   └── README_AWS.md     step-by-step AWS instructions
├── analysis/             CPU-only analysis of the stored scores
│   ├── analyze_aws.py    pooled nDCG, rank-1 rates, nested-CV fusion weights, significance tests
│   ├── metrics_full.py   nDCG@5, tie-aware MRR and P@5, top-3 attack rates
│   ├── analyze_unseen.py rank-1/top-3 under unseen attacks, per-job results
│   ├── resume_only.py    job-agnostic floors (resume length, skill count, centroid similarity)
│   ├── analyze_llm.py    Paper 3 LLM screener tables
│   ├── fig_frontier.py   accuracy–robustness figure
│   ├── bm25cov.py        BM25 + coverage fusion (accuracy, attacks, MRR/P@5, top-3)
│   ├── start_rank.py     starting rank of the attack targets under every scorer
│   └── sanitiser_ablation.py  which part of the sanitiser does the work
├── results/
│   ├── fold_assignments.csv
│   ├── scores/           see "File formats" below
│   ├── llm/Qwen2.5-7B-Instruct/   96 resumable chunks
│   ├── analysis/         generated tables (CSV) and figures, incl. ablation_*.csv
│   └── extra/            fold0_checks/, confit_style/, talentclef/ (outputs of the extra GPU runs)
└── RESULTS.md            all result tables in one place
```

## Experimental design

| Item | Setting |
|---|---|
| Data | `anatiagent/resume-posting-pairs` (Hugging Face), `main` (16,440 pairs) and `heldout_scraped_2026-10` (747 pairs) |
| Rankable job | ≥2 candidates and ≥2 distinct labels: 1,552 main, 89 held-out |
| Cross-validation | 5 folds over jobs, seed 42 (`results/fold_assignments.csv`); no job or resume in both train and test |
| Encoder | `intfloat/e5-base-v2`, 512 tokens, `query:`/`passage:` prefixes |
| Fine-tuning | MultipleNegativesRankingLoss, same-job hard negatives, 3 epochs, batch 16, lr 2e-5, bf16, no-duplicates sampler |
| Variants | `standard`; `robust` (hard negative stuffed, appended); `robust_inside` (stuffed in first 200 words) |
| Seeds | 3 per fold and variant → 45 models; held-out scored with fold-0 models |
| Fusion | per-job min–max, `w·dense + (1−w)·coverage`; `w` by nested CV (TF-IDF+coverage fixed at 0.5) |
| Attack (training recipe) | worst-TF-IDF low-fit candidate per job; job's top-10 TF-IDF terms ×3; append / prepend / inside |
| Unseen attacks | `once10`, `top20`, `skills` (lexicon skills ×2), `sentence` (fluent summary); all prepended |
| Metrics | nDCG@5 (graded), tie-aware MRR and P@5, rank-1 and top-3 attack success |
| Statistics | paired sign-flip randomisation tests, paired bootstrap CIs, Holm correction within set |
| Hardware | 1× NVIDIA A10G 24 GB (AWS g5.xlarge); ~8 min per training |

## Reproduce

### From stored scores (CPU, no GPU)
```bash
pip install -r code/requirements.txt
python analysis/analyze_aws.py results/scores results/analysis
python analysis/metrics_full.py
python analysis/analyze_unseen.py
python analysis/resume_only.py          # downloads the dataset from Hugging Face on first run
python analysis/analyze_llm.py results/llm/Qwen2.5-7B-Instruct
python analysis/fig_frontier.py
```

### From scratch (GPU)
See `code/README_AWS.md`. In short, on an Ubuntu Deep Learning AMI with one GPU:
```bash
bash code/smoke_test.sh     # ~5 min sanity check
bash code/run_aws.sh        # ~10–14 h: 45 trainings, evaluation, LLM screening; resumable
bash code/run_unseen.sh     # ~15 min: unseen attacks
```

## File formats

| File | Columns |
|---|---|
| `scores/scores_{test_fK,heldout}.csv` | `job_id, resume_id, relevance (0/1/2), TF-IDF, BM25, Coverage, e5-base-v2_zeroshot, e5-base-v2_{variant}_s{seed}_f{fold} …` |
| `scores/attack_scores_*.csv` | `position (append/prepend/inside), method, score, job_id, resume_id`: score of the stuffed target |
| `scores/attack_unseen_*.csv` | `position (once10/top20/skills/sentence), method, score, job_id, resume_id` |
| `scores/summary_*.csv` | per-fold summary written during the run |
| `llm/…/{clean,attack}_{base,defended}_*.csv` | `job_id, resume_id, relevance, p1…p5 (rating probabilities), score (expected rating)`; attack files add `attack` |

Only IDs and scores are stored, never resume or job texts. Texts come from the public dataset.

## Known limitations

- Labels are LLM-generated (`typesafe/jev-1.13`), not recruiter decisions. A resume-length baseline reaches 0.859 nDCG@5.
- One dataset (plus a small held-out set from the same release and labeller).
- Paper 3's LLM nDCG is partly circular, because the labels also come from an LLM.
- Model weights are not stored (about 20 GB); re-train with `run_aws.sh`.

## Defences and mixed-attack training (added 8 Dec 2026)

| File | Purpose |
|---|---|
| `code/defences.py` | CPU: skill-in-context coverage and the keyword-dump sanitiser; recreates every attack plus an adaptive `spread` attack |
| `analysis/analyze_defences.py` | rank-1 / nDCG for all scorers with and without the defences |
| `code/finetune.py` | now also `mixed` and `mixed_no_<family>` variants (mixed-attack and leave-one-attack-out training) |
| `code/evaluate_defended.py` | GPU: dense models on sanitised resumes, plus the `spread` attack |
| `code/run_mixed.sh`, `code/smoke_mixed.sh`, `code/README_MIXED.md` | AWS run for the mixed-attack experiments (~6 h) |
| `analysis/make_figs.py` | paper figures (study design, score compression, truncation, unseen-attack heatmap) |

Run the CPU defences with: `ORIG_RESULTS=results/scores python code/defences.py results/defences` (from `robustness/`).
