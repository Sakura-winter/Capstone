# Capstone: Resume–Job Matching under Manipulation

Capstone research project, School of Computer Science and Engineering, Lovely Professional University.

**Authors:**

| Author | ORCID |
|---|---|
| Sumit Kumar Mehta (corresponding, sumitkumar.mehta23@lpu.in) | [0009-0000-7708-3607](https://orcid.org/0009-0000-7708-3607) |
| Sushaant Verma | [0009-0007-3181-2908](https://orcid.org/0009-0007-3181-2908) |
| Manswi Sati | [0009-0007-9202-9773](https://orcid.org/0009-0007-9202-9773) |
| Rohan Kumar | [0009-0006-2785-6775](https://orcid.org/0009-0006-2785-6775) |
| Harshit Mehta | [0009-0004-5865-5269](https://orcid.org/0009-0004-5865-5269) |
| Ankit Kishor | [0009-0009-2273-3743](https://orcid.org/0009-0009-2273-3743) |
| Bittu Kumar | [0009-0001-9677-5702](https://orcid.org/0009-0001-9677-5702) |

This repository holds the experiment code, per-pair scores, results and review data behind three papers on automated resume screening. Manuscript sources and compiled PDFs are not included.

| | Paper | Status | Code and results |
|---|---|---|---|
| 1 | Robustness of resume-ranking models (title withheld during review) | Under double-anonymous review | [`robustness/`](robustness/) |
| 2 | *Gaming the Algorithmic Gatekeeper: A Systematic Review of Applicant Manipulation and Defences in AI-Based Résumé Screening* | Submitted | [`paper2/`](paper2/) |
| 3 | *Hidden Instructions in Resumes: Prompt Injection Against an LLM Resume Screener and a Prompt-Level Defence* | Submitted | [`paper3/`](paper3/) |

The resume-matching application built in the capstone (frontend, backend, Android app) lives on the `resume_frontend`, `resume-backend` and `Android-Application` branches.

---

## Main findings

**Paper 1.** Dataset: [`anatiagent/resume-posting-pairs`](https://huggingface.co/datasets/anatiagent/resume-posting-pairs) (16,440 resume–job pairs, 1,552 rankable jobs, LLM-generated fit labels). 5-fold cross-validation over jobs, 3 seeds, 45 fine-tuned models.

| Method | nDCG@5 (clean) | Attack success, training recipe | Attack success, unseen (range) |
|---|---|---|---|
| TF-IDF | 0.897 | 97.2% | 19.6–97.2% |
| BM25 | 0.893 | 47.9% | 8.4–67.8% |
| TF-IDF + skill coverage | **0.912** | 52.2% | 31.6–56.0% |
| BM25 + skill coverage | 0.910 | 24.3% | 16.7–37.4% |
| e5-base-v2, zero-shot | 0.839 | 76.8% | 25.9–78.6% |
| e5 fine-tuned (FT-standard) | 0.896 | 16.9% | 8.5–15.3% |
| FT-standard + coverage | 0.911 | 12.0% | 6.5–19.4% |
| FT-robust | 0.885 | 5.4% | 6.7–9.7% |
| FT-robust-inside | 0.869 | **0.1%** | 3.0–12.6% |

*Attack success* = share of jobs in which keyword stuffing moves the worst low-fit candidate to rank 1 (prepended payload).

- Fine-tuning closes the accuracy gap between dense and lexical scorers and makes the ranking far harder to game, including under attacks it never saw.
- Zero-shot encoders look robust to *appended* stuffing only because their 512-token window cuts it off.
- A keyword-dump sanitiser cuts TF-IDF attack success from 97% to about 1% at no accuracy cost; its density rule alone gives this protection.
- A job-agnostic baseline (resume length) reaches 0.859 nDCG@5, so the LLM labels partly reflect resume properties rather than fit.

**Paper 3.** A zero-shot LLM screener (Qwen2.5-7B-Instruct) ranks candidates most accurately on the LLM-generated labels (nDCG@5 0.930); on human labels this advantage is only partly confirmed (see the paper's limitations) and almost immune to keyword stuffing, but one hidden sentence ranks the worst low-fit candidate first in 69.5% (appended) and 54.9% (prepended) of jobs. A defended prompt lowers this to 25.7% and 15.4% without loss of accuracy. Susceptibility differs strongly between models (Gemma 4 E4B 11–18%, Granite-3.1-8B 57–65%). Details: [`paper3/README.md`](paper3/README.md).

Full Paper 1 tables: [`robustness/RESULTS.md`](robustness/RESULTS.md).

---

## Repository map

```
capstone/
├── README.md                   this file
├── .gitignore                  keeps big data and model weights out of git
├── robustness/                 Paper 1 (and the main Qwen run of Paper 3)
│   ├── README.md               how to reproduce, file formats
│   ├── RESULTS.md              all result tables
│   ├── code/                   GPU pipeline: fine-tuning, attacks, evaluation, LLM screening, extra checks
│   ├── analysis/               CPU analysis: tables, significance tests, figures, ablations
│   └── results/
│       ├── scores/             per-pair scores for every method, clean and attacked
│       ├── llm/                Qwen2.5-7B-Instruct screener scores (Paper 3, main run)
│       ├── analysis/           pooled tables, tests, fusion weights, sanitiser ablation, figures
│       └── extra/              fold-0 robustness checks, ConFit v2-style baseline, TalentCLEF check
├── paper3/                     Paper 3: three-model runs, reworded payloads, PDF extraction study
├── paper2/                     Paper 2 systematic-review data, scripts and reference check
├── paper/analysis/             Paper 1 supporting data (held-out evaluation, human-label rescoring input)
├── experiments/                early pilot scripts (baselines, first stuffing tests, laptop fine-tuning)
│   ├── finetune/               first single-seed laptop fine-tuning run (superseded by robustness/)
│   └── human_labels/           blind human-labelling tool (answer key is NOT in git)
├── results/                    early pilot results
├── data/benchmark.csv          small pilot benchmark
└── src/matching.py             early baseline matcher
```

---

## Quick start

**1. Reproduce the tables from the stored scores** (CPU only, no GPU):
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r robustness/code/requirements.txt
cd robustness
python analysis/analyze_aws.py results/scores results/analysis   # Paper 1 main tables + significance tests
python analysis/metrics_full.py                                   # nDCG, tie-aware MRR/P@5, top-3 rates
python analysis/analyze_unseen.py                                 # unseen-attack table
python analysis/resume_only.py                                    # job-agnostic floors
python analysis/bm25cov.py                                        # BM25 + coverage
python analysis/start_rank.py                                     # starting rank of the attack targets
python analysis/sanitiser_ablation.py                             # sanitiser ablation
cd .. && python paper3/analysis/analysis.py                       # Paper 3 tables
python paper3/analysis/summarize_variants.py                      # Paper 3 three-model table
```

**2. Re-run the experiments from scratch** (one NVIDIA A10G or larger): see [`robustness/README.md`](robustness/README.md), [`robustness/code/README_AWS.md`](robustness/code/README_AWS.md) and [`paper3/README.md`](paper3/README.md).

The dataset downloads automatically from Hugging Face on first use. Nothing large needs to be committed.

---

## Not in this repository (on purpose)

| Item | Why | How to get it |
|---|---|---|
| Fine-tuned model weights (45 models, ~20 GB) | Too large for git | Re-train with `robustness/code/run_aws.sh` |
| `data/real_resume_job_pairs.csv`, `results/all_matching_scores.csv` (~220 MB each) | Over GitHub's 100 MB limit | Re-downloaded / regenerated by the scripts |
| TalentCLEF 2026 Task A data | Distributed by its organisers | [Zenodo, DOI 10.5281/zenodo.17625261](https://doi.org/10.5281/zenodo.17625261) |
| Human-labelling answer key | Annotators must not see it | Kept locally by the corresponding author |

---

## Ethics and AI use

The datasets are public. This repository stores only job and resume IDs and model scores, never resume or job texts. Keyword stuffing and prompt injection are studied to measure and defend screening systems, not to help applicants game them. As stated in the papers, LLM-based assistants were used for language editing, for checking code, and to speed up literature search, experiment scripting and analysis. The authors re-ran the experiments, checked every result against the stored outputs and take full responsibility for the content.

## Citation

Citations will be added once the papers are published.
