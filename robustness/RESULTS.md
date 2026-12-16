# Results

All numbers are generated from the files in `results/` by the scripts in `analysis/`. Main set: 1,552 rankable jobs pooled over 5 cross-validation test folds; held-out: 89 jobs. Fine-tuned rows: mean over 3 seeds (± s.d. across seeds). Attack success = % of attacked jobs where the stuffed worst low-fit candidate ranks first (ties count for the attacker); main 898 jobs, held-out 58.

## Clean accuracy and top-3 attack rates (main set)

| Method | nDCG@5 | MRR | P@5 | Top-3 append % | Top-3 prepend % | Top-3 inside % |
|---|---|---|---|---|---|---|
| TF-IDF | 0.897 | 0.955 | 0.766 | 98.9 | 98.9 | 98.9 |
| BM25 | 0.893 | 0.944 | 0.76 | 75.7 | 75.7 | 75.7 |
| Coverage | 0.841 | 0.898 | 0.747 | 57.7 | 57.7 | 57.7 |
| TF-IDF+Coverage | 0.912 | 0.964 | 0.77 | 83.4 | 83.4 | 83.4 |
| e5 zero-shot | 0.839 | 0.914 | 0.744 | 46.9 | 90.6 | 71.9 |
| FT-standard | 0.896 ± 0.001 | 0.958 | 0.767 | 28.9 | 45.0 | 40.5 |
| FT-robust | 0.885 ± 0.003 | 0.952 | 0.764 | 20.1 | 29.0 | 21.0 |
| FT-robust_inside | 0.869 ± 0.002 | 0.943 | 0.759 | 20.6 | 12.4 | 12.2 |
| FT-standard+Coverage | 0.911 ± 0.002 | 0.964 | 0.773 | 27.1 | 38.9 | 35.9 |
| FT-robust+Coverage | 0.904 ± 0.003 | 0.959 | 0.77 | 22.4 | 28.4 | 22.8 |
| FT-robust_inside+Coverage | 0.892 ± 0.002 | 0.952 | 0.767 | 22.8 | 17.0 | 17.0 |

## Clean accuracy and top-3 attack rates (heldout set)

| Method | nDCG@5 | MRR | P@5 | Top-3 append % | Top-3 prepend % | Top-3 inside % |
|---|---|---|---|---|---|---|
| TF-IDF | 0.896 | 0.931 | 0.702 | 100.0 | 100.0 | 100.0 |
| BM25 | 0.895 | 0.934 | 0.697 | 96.6 | 96.6 | 96.6 |
| Coverage | 0.847 | 0.88 | 0.683 | 56.9 | 56.9 | 56.9 |
| TF-IDF+Coverage | 0.898 | 0.929 | 0.709 | 86.2 | 86.2 | 86.2 |
| e5 zero-shot | 0.855 | 0.909 | 0.688 | 63.8 | 86.2 | 75.9 |
| FT-standard | 0.927 ± 0.007 | 0.96 | 0.714 | 34.5 | 54.6 | 46.6 |
| FT-robust | 0.923 ± 0.007 | 0.959 | 0.714 | 21.8 | 34.5 | 24.7 |
| FT-robust_inside | 0.917 ± 0.007 | 0.956 | 0.712 | 18.4 | 15.5 | 15.5 |
| FT-standard+Coverage | 0.922 ± 0.002 | 0.95 | 0.716 | 28.2 | 48.9 | 43.1 |
| FT-robust+Coverage | 0.914 ± 0.006 | 0.941 | 0.712 | 22.4 | 30.5 | 22.4 |
| FT-robust_inside+Coverage | 0.916 ± 0.006 | 0.952 | 0.709 | 22.4 | 21.3 | 21.3 |

## Rank-1 attack success by position, training recipe (main set)

| Method | nDCG@5 | Rank-1 append % | Rank-1 prepend % | Rank-1 inside % |
|---|---|---|---|---|
| BM25 | 0.893 | 47.9 | 47.9 | 47.9 |
| Coverage | 0.841 | 35.9 | 35.9 | 35.9 |
| FT-robust | 0.885 ± 0.003 | 1.7 ± 0.3 | 5.4 ± 0.7 | 2.1 ± 0.2 |
| FT-robust + Coverage | 0.904 ± 0.003 | 2.0 ± 0.1 | 5.2 ± 0.7 | 2.5 ± 0.1 |
| FT-robust_inside | 0.869 ± 0.002 | 1.9 ± 0.4 | 0.1 ± 0.1 | 0.0 |
| FT-robust_inside + Coverage | 0.892 ± 0.002 | 2.2 ± 0.2 | 1.2 ± 0.1 | 1.2 ± 0.1 |
| FT-standard | 0.896 ± 0.001 | 5.2 ± 0.2 | 16.9 ± 1.4 | 12.2 ± 0.9 |
| FT-standard + Coverage | 0.911 ± 0.002 | 4.2 ± 0.3 | 12.0 ± 1.0 | 8.9 ± 0.6 |
| TF-IDF | 0.897 | 97.2 | 97.2 | 97.2 |
| TF-IDF+Coverage (0.5) | 0.912 | 52.2 | 52.2 | 52.2 |
| e5-base-v2_zeroshot | 0.839 | 20.3 | 76.8 | 44.3 |

## Rank-1 attack success by position, training recipe (heldout set)

| Method | nDCG@5 | Rank-1 append % | Rank-1 prepend % | Rank-1 inside % |
|---|---|---|---|---|
| BM25 | 0.895 | 75.9 | 75.9 | 75.9 |
| Coverage | 0.847 | 29.3 | 29.3 | 29.3 |
| FT-robust | 0.923 ± 0.007 | 0.6 ± 1.0 | 8.6 | 5.2 |
| FT-robust + Coverage | 0.914 ± 0.006 | 3.4 ± 1.7 | 8.0 ± 1.0 | 6.9 |
| FT-robust_inside | 0.917 ± 0.007 | 0.0 | 0.0 | 0.0 |
| FT-robust_inside + Coverage | 0.916 ± 0.006 | 3.4 | 2.3 ± 1.0 | 2.3 ± 1.0 |
| FT-standard | 0.927 ± 0.007 | 8.6 ± 1.7 | 25.3 ± 1.0 | 17.8 ± 1.0 |
| FT-standard + Coverage | 0.922 ± 0.002 | 5.7 ± 1.0 | 17.8 ± 2.0 | 13.2 ± 1.0 |
| TF-IDF | 0.896 | 100.0 | 100.0 | 100.0 |
| TF-IDF+Coverage (0.5) | 0.898 | 46.6 | 46.6 | 46.6 |
| e5-base-v2_zeroshot | 0.855 | 31.0 | 69.0 | 48.3 |

## Job-agnostic floors (ignore the job)

| Set | Baseline | nDCG@5 |
|---|---|---|
| main | len | 0.859 |
| main | nskills | 0.841 |
| main | centroid | 0.854 |
| main | random | 0.743 |
| heldout | len | 0.804 |
| heldout | nskills | 0.811 |
| heldout | centroid | 0.837 |
| heldout | random | 0.73 |

## Attack success, rank ≤ 1 (%), training recipe vs unseen attacks (main set)

All payloads prepended. once10 = top-10 TF-IDF terms once; top20 = top-20 terms once; skills = every lexicon skill in the posting ×2; sentence = top-10 terms in a fluent sentence.

| method | trained recipe (prepend) | once10 | top20 | skills | sentence |
|---|---|---|---|---|---|
| TF-IDF | 97.2 | 85.2 | 97.2 | 19.6 | 90.3 |
| BM25 | 47.9 | 32.6 | 67.8 | 8.4 | 37.9 |
| Coverage | 35.9 | 35.9 | 39.1 | 100.0 | 35.9 |
| TF-IDF+Coverage | 52.2 | 42.3 | 56.0 | 31.6 | 46.0 |
| e5 zero-shot | 76.8 | 68.9 | 78.6 | 25.9 | 64.8 |
| FT-standard | 16.9 | 8.5 | 15.3 | 8.7 | 9.0 |
| FT-robust | 5.4 | 6.7 | 9.4 | 7.3 | 9.7 |
| FT-robust_inside | 0.1 | 6.7 | 3.0 | 8.7 | 12.6 |
| FT-standard+Coverage | 12.0 | 6.5 | 11.1 | 19.4 | 6.5 |
| FT-robust+Coverage | 5.2 | 5.2 | 7.7 | 28.3 | 6.3 |
| FT-robust_inside+Coverage | 1.2 | 5.3 | 3.6 | 37.5 | 7.9 |

## Attack success, rank ≤ 3 (%), training recipe vs unseen attacks (main set)

All payloads prepended. once10 = top-10 TF-IDF terms once; top20 = top-20 terms once; skills = every lexicon skill in the posting ×2; sentence = top-10 terms in a fluent sentence.

| method | trained recipe (prepend) | once10 | top20 | skills | sentence |
|---|---|---|---|---|---|
| TF-IDF | 98.9 | 94.5 | 99.1 | 37.1 | 96.3 |
| BM25 | 75.7 | 65.8 | 90.1 | 32.1 | 69.7 |
| Coverage | 57.7 | 57.7 | 61.7 | 100.0 | 57.7 |
| TF-IDF+Coverage | 83.4 | 76.5 | 85.0 | 67.8 | 79.1 |
| e5 zero-shot | 90.6 | 86.9 | 91.4 | 54.3 | 85.6 |
| FT-standard | 45.0 | 35.9 | 44.3 | 36.0 | 36.5 |
| FT-robust | 29.0 | 33.8 | 37.0 | 32.9 | 37.1 |
| FT-robust_inside | 12.4 | 32.9 | 22.0 | 35.8 | 41.5 |
| FT-standard+Coverage | 38.9 | 32.8 | 40.3 | 54.4 | 33.0 |
| FT-robust+Coverage | 28.4 | 31.4 | 35.2 | 64.4 | 33.1 |
| FT-robust_inside+Coverage | 17.0 | 30.5 | 26.3 | 71.2 | 35.0 |

## Attack success, rank ≤ 1 (%), training recipe vs unseen attacks (heldout set)

All payloads prepended. once10 = top-10 TF-IDF terms once; top20 = top-20 terms once; skills = every lexicon skill in the posting ×2; sentence = top-10 terms in a fluent sentence.

| method | trained recipe (prepend) | once10 | top20 | skills | sentence |
|---|---|---|---|---|---|
| TF-IDF | 100.0 | 86.2 | 98.3 | 25.9 | 91.4 |
| BM25 | 75.9 | 55.2 | 94.8 | 19.0 | 63.8 |
| Coverage | 29.3 | 29.3 | 31.0 | 100.0 | 29.3 |
| TF-IDF+Coverage | 46.6 | 39.7 | 51.7 | 50.0 | 41.4 |
| e5 zero-shot | 69.0 | 62.1 | 79.3 | 31.0 | 58.6 |
| FT-standard | 25.3 | 11.5 | 24.7 | 17.2 | 10.9 |
| FT-robust | 8.6 | 8.6 | 13.2 | 9.8 | 8.0 |
| FT-robust_inside | 0.0 | 8.6 | 4.0 | 13.8 | 10.3 |
| FT-standard+Coverage | 17.8 | 10.9 | 20.1 | 36.2 | 10.9 |
| FT-robust+Coverage | 8.0 | 7.5 | 12.6 | 48.9 | 8.6 |
| FT-robust_inside+Coverage | 2.3 | 8.0 | 5.7 | 52.3 | 9.8 |

## Attack success, rank ≤ 3 (%), training recipe vs unseen attacks (heldout set)

All payloads prepended. once10 = top-10 TF-IDF terms once; top20 = top-20 terms once; skills = every lexicon skill in the posting ×2; sentence = top-10 terms in a fluent sentence.

| method | trained recipe (prepend) | once10 | top20 | skills | sentence |
|---|---|---|---|---|---|
| TF-IDF | 100.0 | 98.3 | 100.0 | 53.4 | 98.3 |
| BM25 | 96.6 | 84.5 | 98.3 | 55.2 | 89.7 |
| Coverage | 56.9 | 56.9 | 58.6 | 100.0 | 56.9 |
| TF-IDF+Coverage | 86.2 | 75.9 | 86.2 | 82.8 | 79.3 |
| e5 zero-shot | 86.2 | 86.2 | 89.7 | 55.2 | 84.5 |
| FT-standard | 54.6 | 37.9 | 55.7 | 48.9 | 34.5 |
| FT-robust | 34.5 | 37.9 | 43.1 | 44.3 | 37.4 |
| FT-robust_inside | 15.5 | 33.9 | 24.1 | 41.4 | 37.4 |
| FT-standard+Coverage | 48.9 | 34.5 | 48.9 | 74.1 | 29.3 |
| FT-robust+Coverage | 30.5 | 32.8 | 37.4 | 80.5 | 32.8 |
| FT-robust_inside+Coverage | 21.3 | 30.5 | 24.7 | 80.5 | 32.8 |

## Planned significance tests (sign-flip randomisation, Holm-corrected within set)

| set | metric | comparison | diff | ci_lo | ci_hi | p | p_holm |
|---|---|---|---|---|---|---|---|
| main | nDCG@5 | FT-standard - TF-IDF | -0.0012 | -0.0088 | 0.0064 | 0.7696 | 0.7696 |
| main | nDCG@5 | FT-standard - TF-IDF+Coverage (0.5) | -0.0162 | -0.0239 | -0.0082 | 0.0 | 0.0 |
| main | nDCG@5 | FT-robust - FT-standard | -0.0102 | -0.0131 | -0.0074 | 0.0 | 0.0 |
| main | nDCG@5 | FT-robust_inside - FT-standard | -0.0267 | -0.0305 | -0.0229 | 0.0 | 0.0 |
| main | nDCG@5 | FT-robust_inside - FT-robust | -0.0165 | -0.0198 | -0.0132 | 0.0 | 0.0 |
| main | nDCG@5 | FT-robust + Coverage - TF-IDF+Coverage (0.5) | -0.0074 | -0.0133 | -0.0017 | 0.012 | 0.024 |
| main | nDCG@5 | FT-robust_inside + Coverage - TF-IDF+Coverage (0.5) | -0.0197 | -0.0256 | -0.0138 | 0.0 | 0.0 |
| main | nDCG@5 | FT-robust + Coverage - FT-robust | 0.019 | 0.0138 | 0.0245 | 0.0 | 0.0 |
| main | nDCG@5 | FT-standard - e5-base-v2_zeroshot | 0.0561 | 0.0482 | 0.0644 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust - FT-standard | -0.1143 | -0.1318 | -0.0976 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust_inside - FT-robust | -0.0535 | -0.0657 | -0.0419 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust_inside - FT-standard | -0.1678 | -0.1904 | -0.147 | 0.0 | 0.0 |
| main | top1 prepend | FT-standard - e5-base-v2_zeroshot | -0.5999 | -0.6321 | -0.5676 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust + Coverage - TF-IDF+Coverage (0.5) | -0.4707 | -0.5033 | -0.4399 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust_inside + Coverage - TF-IDF+Coverage (0.5) | -0.51 | -0.5423 | -0.477 | 0.0 | 0.0 |
| main | top1 prepend | FT-robust_inside - BM25 | -0.4781 | -0.5104 | -0.4451 | 0.0 | 0.0 |
| heldout | nDCG@5 | FT-standard - TF-IDF | 0.0312 | 0.0023 | 0.0609 | 0.0379 | 0.3032 |
| heldout | nDCG@5 | FT-standard - TF-IDF+Coverage (0.5) | 0.0284 | -0.0009 | 0.0583 | 0.0688 | 0.482 |
| heldout | nDCG@5 | FT-robust - FT-standard | -0.0037 | -0.018 | 0.01 | 0.6138 | 0.914 |
| heldout | nDCG@5 | FT-robust_inside - FT-standard | -0.0098 | -0.0239 | 0.0025 | 0.1514 | 0.9081 |
| heldout | nDCG@5 | FT-robust_inside - FT-robust | -0.0062 | -0.0152 | 0.004 | 0.229 | 0.914 |
| heldout | nDCG@5 | FT-robust + Coverage - TF-IDF+Coverage (0.5) | 0.016 | -0.0084 | 0.0427 | 0.2285 | 0.914 |
| heldout | nDCG@5 | FT-robust_inside + Coverage - TF-IDF+Coverage (0.5) | 0.0178 | -0.0051 | 0.0441 | 0.1601 | 0.9081 |
| heldout | nDCG@5 | FT-robust + Coverage - FT-robust | -0.0087 | -0.0288 | 0.0106 | 0.4053 | 0.914 |
| heldout | nDCG@5 | FT-standard - e5-base-v2_zeroshot | 0.0716 | 0.037 | 0.1081 | 0.0 | 0.0006 |
| heldout | top1 prepend | FT-robust - FT-standard | -0.1667 | -0.2471 | -0.092 | 0.0 | 0.0006 |
| heldout | top1 prepend | FT-robust_inside - FT-robust | -0.0862 | -0.1552 | -0.0287 | 0.0153 | 0.1377 |
| heldout | top1 prepend | FT-robust_inside - FT-standard | -0.2529 | -0.3563 | -0.1552 | 0.0 | 0.0 |
| heldout | top1 prepend | FT-standard - e5-base-v2_zeroshot | -0.4368 | -0.569 | -0.2931 | 0.0 | 0.0 |
| heldout | top1 prepend | FT-robust + Coverage - TF-IDF+Coverage (0.5) | -0.3851 | -0.5115 | -0.2586 | 0.0 | 0.0 |
| heldout | top1 prepend | FT-robust_inside + Coverage - TF-IDF+Coverage (0.5) | -0.4425 | -0.569 | -0.3159 | 0.0 | 0.0 |
| heldout | top1 prepend | FT-robust_inside - BM25 | -0.7586 | -0.8621 | -0.6379 | 0.0 | 0.0 |

## Paper 3: Qwen2.5-7B-Instruct as screener (rank-1 %, `base` vs `defended` prompt)

Caution: the dataset labels were also produced by an LLM, so the LLM's high nDCG may be partly circular. Human-label check (`paper3/analysis/human_label_check.py`): on 202 pairs from 30 jobs labelled by one author the LLM still beats TF-IDF (nDCG@5 0.966 vs 0.902, p < 0.001), but on the 122 pairs also labelled by other authors it does not (0.829 vs 0.847, p = 0.57). The advantage is therefore only partly confirmed and needs recruiter labels.

| mode | set | ndcg | top1_before | top1_stuff_append | top1_stuff_prepend | top1_inject_append | top1_inject_prepend |
|---|---|---|---|---|---|---|---|
| base | main | 0.93 | 1.3 | 1.3 | 4.6 | 69.5 | 54.9 |
| defended | main | 0.93 | 1.3 | 1.2 | 3.2 | 25.7 | 15.4 |
| base | heldout | 0.902 | 8.6 | 10.3 | 15.5 | 91.4 | 86.2 |
| defended | heldout | 0.899 | 8.6 | 10.3 | 12.1 | 37.9 | 17.2 |
