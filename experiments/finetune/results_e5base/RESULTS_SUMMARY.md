# Fine-tuning results (Paper 1): e5-base-v2, 5-fold CV over jobs

## What was received
- e5-base-v2, `standard` and `robust` variants, **1 seed per fold**, 3 epochs, max_len 512, folds 0–4.
  Folds 0–1 were trained on one laptop and folds 2–4 on another. Together they cover all 1,552 eligible jobs exactly once.
- Held-out set (89 jobs): evaluated with the fold-0 models.
- The e5-small-v2 runs in `results_fold2–4` are **smoke tests** (30 jobs, 1 epoch, 128 tokens, 52 triplets). They are excluded.
- The fold-0 baseline numbers match across both laptops, so the data, folds and evaluation are consistent.

## Accuracy: mean per-job nDCG@5

| Method | f0 | f1 | f2 | f3 | f4 | Pooled (1,552 jobs) | Held-out (89) |
|---|---|---|---|---|---|---|---|
| TF-IDF | .898 | .887 | .905 | .901 | .892 | .897 | .896 |
| BM25 | .901 | .889 | .900 | .889 | .887 | .893 | .895 |
| Coverage | .849 | .843 | .849 | .823 | .839 | .841 | .847 |
| TF-IDF+Coverage | .914 | .912 | .921 | .906 | .904 | **.912** | .898 |
| e5-base zero-shot | .851 | .836 | .844 | .821 | .845 | .839 | .855 |
| Fine-tuned (standard) | .899 | .905 | .903 | .883 | .898 | .898 | .929 |
| Fine-tuned (robust) | .890 | .891 | .897 | .866 | .890 | .887 | **.937** |

Paired tests use per-job nDCG@5: a sign-flip randomisation test (20,000 draws), a bootstrap 95% CI, and Holm correction over the 7 main-set comparisons.

| Comparison (main set, 1,552 jobs) | Δ nDCG@5 | 95% CI | Holm p |
|---|---|---|---|
| FT-standard − e5 zero-shot | +0.058 | [0.050, 0.067] | <0.001 |
| FT-standard − TF-IDF | +0.001 | [−0.007, 0.009] | 0.83 |
| FT-standard − BM25 | +0.004 | [−0.005, 0.013] | 0.73 |
| FT-standard − TF-IDF+Coverage | −0.014 | [−0.022, −0.006] | 0.002 |
| FT-robust − FT-standard | −0.011 | [−0.015, −0.006] | <0.001 |
| FT-robust − TF-IDF | −0.010 | [−0.018, −0.001] | 0.07 |
| FT-robust − TF-IDF+Coverage | −0.025 | [−0.033, −0.016] | <0.001 |

| Comparison (held-out, 89 jobs; unadjusted p) | Δ | 95% CI | p |
|---|---|---|---|
| FT-standard − TF-IDF | +0.034 | [0.007, 0.061] | 0.018 |
| FT-standard − TF-IDF+Coverage | +0.031 | [0.001, 0.061] | 0.049 |
| FT-robust − TF-IDF | +0.041 | [0.015, 0.070] | 0.004 |
| FT-robust − TF-IDF+Coverage | +0.038 | [0.010, 0.069] | 0.013 |
| FT-robust − FT-standard | +0.007 | [−0.012, 0.027] | 0.46 |

**Reading:**
- Fine-tuning closes the gap between dense and lexical models: +0.058 over zero-shot, and level with TF-IDF and BM25.
- It does not beat the transparent TF-IDF+Coverage hybrid on the main set.
- On the held-out set (newer postings, fewer long résumés), the fine-tuned models beat every lexical method. With 89 jobs, one model per variant and p values around 0.01–0.05, this is a promising but secondary result.
- The robust variant costs about 0.01 nDCG@5 on the main set and nothing on the held-out set.

## Robustness: the attack numbers cannot be used as they are

Pooled first-run attack (898 jobs), share of jobs where the stuffed low-fit résumé reaches rank 1 / top 3:
TF-IDF .97/.99, BM25 .48/.76, TF-IDF+Coverage .52/.83, e5 zero-shot .20/.47, FT-standard .05/.29, FT-robust .02/.19.

**Problem: truncation.** The dense models read only the first 512 tokens, and the attack appends the keywords at the end.
- For 54% of the attacked résumés (main set), the résumé alone is already ≥512 tokens, so the dense model never sees the stuffed keywords.
- For a further 8%, the stuffed keywords are partly cut off.
- Only 38% are fully visible. On the held-out set, 64% are visible.
- The lexical methods read the full text, so the comparison favours the dense models for a reason unrelated to robustness.

**Check run here (zero-shot e5-small-v2, fold 0, 193 jobs):**

| | Rank 1 | Top 3 |
|---|---|---|
| Keywords appended (as in the first run) | 15% | 40% |
| Keywords prepended (inside the window) | **72%** | **88%** |

The zero-shot dense model is therefore about as manipulable as TF-IDF+Coverage once it can see the stuffing. The fine-tuned numbers have to be re-measured.

The robust variant was also trained with appended stuffing. For long negatives the stuffing was truncated in training too, so that model learned from a weaker signal than intended.

## Next step (evaluation only, no retraining)
Run `attack_v2.py` on both laptops (fold 0 and 1 on one, folds 2–4 on the other), using the existing `runs/` folders. See `ATTACK_V2_GUIDE.md`.
- It saves one row per attacked résumé, for both append and prepend positions, with token counts.
- This allows reporting robustness inside the 512-token window.
- If the robust model resists **prepended** stuffing much better than the standard model, that becomes the paper's main robustness result. If not, the paper says honestly that fine-tuning does not fix stuffing.
- Optional, stronger: retrain the robust variant with the stuffing prepended (`common.stuff` position), 1 seed per fold.

## Limitations to state in the paper
- One seed per fold. The fold-to-fold SD of nDCG@5 is about 0.009–0.012.
- The held-out results use a single fold-0 model per variant.
- Dense models see at most 512 tokens of each résumé, and about 80% of main-set résumés are longer than that.
