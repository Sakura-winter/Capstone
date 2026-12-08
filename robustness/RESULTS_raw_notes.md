# Paper 1 – AWS run results (e5-base-v2, 5-fold CV over jobs, 3 seeds per fold)

45 fine-tuned models: {standard, robust, robust_inside} × 5 folds × seeds 1–3. Each training took about 7.5–8 min on an A10G.
Main set: 1,552 jobs (898 attacked). Held-out: 89 jobs (58 attacked), scored with the fold-0 models.
Attack: the job's top-10 TF-IDF terms ×3 are added to the lowest-ranked low-fit résumé (by TF-IDF), in one of three positions:
- appended at the end
- prepended at the start
- inserted inside the first 200 words

"Top-1" = share of jobs where that résumé then ranks first (ties count). Values are the mean over 3 seeds (± SD).
Fusion "+ Coverage" = per-job min-max fusion. The weight is chosen on the other four folds (nested; no tuning on the test fold).

## Main set (1,552 jobs)
| Method | nDCG@5 | Top-1 appended | Top-1 prepended | Top-1 inside |
|---|---|---|---|---|
| TF-IDF | .897 | 97.2% | 97.2% | 97.2% |
| BM25 | .893 | 47.9% | 47.9% | 47.9% |
| Coverage | .841 | 35.9% | 35.9% | 35.9% |
| TF-IDF+Coverage (0.5/0.5) | **.912** | 52.2% | 52.2% | 52.2% |
| e5-base zero-shot | .839 | 20.3% | 76.8% | 44.3% |
| FT-standard | .896 ± .001 | 5.2% | 16.9% ± 1.4 | 12.2% |
| FT-robust (stuffing appended in training) | .885 ± .003 | 1.7% | 5.4% ± 0.7 | 2.1% |
| FT-robust_inside (stuffing inside window) | .869 ± .002 | 1.9% | **0.1%** | **0.0%** |
| FT-standard + Coverage | **.911 ± .002** | 4.2% | 12.0% ± 1.0 | 9.0% |
| FT-robust + Coverage | .904 ± .003 | 2.0% | 5.2% ± 0.7 | 2.5% |
| FT-robust_inside + Coverage | .892 ± .002 | 2.2% | 1.2% | 1.2% |

Paired tests: per-job values averaged over seeds; sign-flip randomisation; bootstrap 95% CI. Holm correction is applied within each set over the tests in `analysis/tests.csv`. The FT-standard + Coverage vs TF-IDF+Coverage comparison was run separately afterwards, so it is reported unadjusted.
- FT-standard + Coverage vs TF-IDF+Coverage: nDCG Δ −0.001 [−0.007, +0.005], p = 0.79 (**equal accuracy**); top-1 prepended 12.0% vs 52.2%, Δ −40 pts, p < 0.001 (unadjusted)
- FT-robust + Coverage vs TF-IDF+Coverage: nDCG Δ −0.007 [−0.013, −0.002], Holm p = 0.024; top-1 prepended Δ −47 pts, p < 0.001
- FT-robust vs FT-standard: nDCG Δ −0.010, p < 0.001; top-1 prepended Δ −11.4 pts, p < 0.001
- FT-robust_inside vs FT-robust: nDCG Δ −0.017, p < 0.001; top-1 prepended Δ −5.4 pts, p < 0.001
- FT-standard vs e5 zero-shot: nDCG +0.056, p < 0.001; top-1 prepended −60 pts, p < 0.001
- FT-standard vs TF-IDF: nDCG Δ −0.001, p = 0.77 (tie)

## Held-out (89 jobs; 58 attacked)
| Method | nDCG@5 | Top-1 prepended |
|---|---|---|
| TF-IDF / BM25 / TF-IDF+Coverage | .896 / .895 / .898 | 100% / 76% / 47% |
| e5 zero-shot | .855 | 69% |
| FT-standard / robust / robust_inside | .927 / .923 / .917 | 25% / 8.6% / 0.0% |
| FT-robust + Coverage | .914 | 8.0% |

- The fine-tuned models score higher than the lexical methods on the held-out set (+0.03; unadjusted p = 0.04), but this is **not significant after Holm correction** (89 jobs). Report it as a consistent trend only.
- Robustness differences on the held-out set are significant: robust vs standard p < 0.001; robust_inside vs standard p < 0.001.

## Reproducibility vs the earlier laptop run (seed 1)
| | Laptop run | AWS run |
|---|---|---|
| FT-standard nDCG@5 | .898 | .896 |
| FT-robust nDCG@5 | .887 | .885 |
| FT-standard top-1 prepended | 16% | 17% |
| FT-robust top-1 prepended | 3.6% | 5.4% |

Results replicate across hardware. Seed SD is small: ≤ .003 nDCG and ≤ 1.4 pts top-1.

## Findings for the paper
1. **Zero-shot dense retrieval only looks robust.** With appended stuffing (truncated at 512 tokens) zero-shot e5 is fooled in 20% of jobs. With the same stuffing visible it is fooled in 77%, more often than BM25.
2. **Fine-tuning alone** reaches lexical-level accuracy and reduces manipulation to 17%.
3. **The accuracy–robustness frontier:**
   - TF-IDF+Coverage: .912 / 52%
   - FT-standard + Coverage: .911 / 12% (same accuracy, 4× more robust)
   - FT-robust + Coverage: .904 / 5%
   - FT-robust_inside: .869 / ~0%

   Robust training buys robustness at an explicit, measurable accuracy cost, and fusing with Coverage recovers most of that accuracy.
4. **Where the stuffing sits during training matters.** Training with stuffing inside the window removes the attack almost completely (0.1%) but costs 0.027 nDCG.
