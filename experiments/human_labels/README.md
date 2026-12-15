# Human label check (Paper 1)

A browser tool for labelling resume–job fit without seeing the LLM labels or any system scores.

## Sample
30 jobs (all 7 domains, roughly in proportion) with all 5–8 candidates of each job, 202 pairs. Whole jobs were sampled so that the methods can also be re-ranked with human labels. Jobs were drawn at random (seed 2026) from those having all three fit levels. The answer key (the LLM labels for these pairs) is not in the repository.

## Labelling
1. Open `resume_fit_labelling.html` in a browser (no login or internet needed), enter your name and press **Start labelling**.
2. For each candidate, choose **Low**, **Medium** or **High** (or press 1/2/3). Work is saved in the browser automatically.
3. Work alone. You may look up what an unfamiliar technology is, but the fit judgement must be your own: do not paste resumes or postings into an AI tool or ask it for a verdict.
4. At the end, press **Finish & download** and save the CSV.

## Analysis
```bash
python analyze_labels.py labels_<annotator1>.csv labels_<annotator2>.csv
```
Prints agreement with the LLM labels and between annotators (quadratic-weighted kappa) and the method ranking under each label source, and saves `human_label_results.csv`. It needs the answer key in this folder and `needs_paper_analysis/scores_compact.csv` (a copy of `paper/analysis/scores_compact.csv`).
