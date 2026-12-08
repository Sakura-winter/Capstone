# Resume–Job Matching: Accuracy, Robustness and Validity

Capstone research project, School of Computer Science and Engineering, Lovely Professional University.

**Authors:** Sumit Kumar Mehta (corresponding, sumitkumar.mehta23@lpu.in), Sushaant Verma, Harshit Mehta, Ankit Kishor, Rohan Kumar, Bittu Kumar

This branch (`sumit-features-experiments`) contains the code, results and paper sources for three papers on automated resume screening:

| | Paper | Status | Folder |
|---|---|---|---|
| 1 | *Accurate, Transparent, or Hard to Game? Lexical, Dense and Fine-Tuned Scoring for Resume–Job Ranking under Keyword Stuffing* | Draft complete | [`paper1_robustness/`](paper1_robustness/), experiments in [`robustness/`](robustness/) |
| 2 | Systematic review of AI resume screening (111 studies) | Prepared for SN Computer Science | [`paper2/`](paper2/) |
| 3 | LLM screeners under keyword stuffing and hidden prompt injection | Results ready, draft in progress | results in [`robustness/results/llm/`](robustness/results/llm/) |

---

## Main findings (Paper 1)

Dataset: [`anatiagent/resume-posting-pairs`](https://huggingface.co/datasets/anatiagent/resume-posting-pairs) (16,440 resume–job pairs, 1,552 rankable jobs, LLM-generated fit labels). 5-fold cross-validation over jobs, 3 seeds, 45 fine-tuned models.

| Method | nDCG@5 (clean) | Attack success, training recipe | Attack success, unseen (range) |
|---|---|---|---|
| TF-IDF | 0.897 | 97.2% | 19.6–97.2% |
| BM25 | 0.893 | 47.9% | 8.4–67.8% |
| TF-IDF + skill coverage | **0.912** | 52.2% | 31.6–56.0% |
| e5-base-v2, zero-shot | 0.839 | 76.8% | 25.9–78.6% |
| e5 fine-tuned (FT-standard) | 0.896 | 16.9% | 8.5–15.3% |
| FT-standard + coverage | 0.911 | 12.0% | 6.5–19.4% |
| FT-robust | 0.885 | 5.4% | 6.7–9.7% |
| FT-robust-inside | 0.869 | **0.1%** | 3.0–12.6% |

*Attack success* = share of jobs in which keyword stuffing moves the worst low-fit candidate to rank 1 (prepended payload).

- Fine-tuning closes the accuracy gap between dense and lexical scorers and makes the ranking far harder to game, including under attacks it never saw.
- Robust (adversarial) training mainly protects against the stuffing recipe it was trained on.
- Zero-shot encoders look robust to *appended* stuffing only because their 512-token window cuts it off.
- Skill-coverage fusion improves accuracy but can be gamed with a plain list of the posting's skills.
- A job-agnostic baseline (resume length) reaches 0.859 nDCG@5, so the LLM labels partly reflect resume properties rather than fit.

Full tables: [`robustness/RESULTS.md`](robustness/RESULTS.md).

---

## Repository map

```
capstone/
├── README.md                   this file
├── PUSH_CHECKLIST.md           steps to complete before pushing
├── .gitignore                  keeps secrets, big data and model weights out of git
├── robustness/                 Paper 1 + Paper 3 experiments (main work)
│   ├── README.md               how to reproduce, file formats
│   ├── RESULTS.md              all result tables
│   ├── code/                   GPU pipeline: fine-tuning, attacks, evaluation, LLM screening (AWS)
│   ├── analysis/               CPU analysis: tables, significance tests, figures
│   └── results/
│       ├── fold_assignments.csv    job -> fold (seed 42)
│       ├── scores/             per-pair scores for every method, clean and attacked
│       ├── llm/                Qwen2.5-7B-Instruct screener scores (Paper 3)
│       └── analysis/           pooled tables, tests, fusion weights, figures
├── paper1_robustness/          Paper 1 LaTeX source + compiled PDF
├── paper/                      earlier Paper 1 draft (zero-shot only; superseded, kept for history)
├── paper2/                     Paper 2 (systematic review) source, review data, submission files
├── experiments/                early pilot scripts (baselines, first stuffing tests, laptop fine-tuning)
│   ├── finetune/               first single-seed laptop fine-tuning run (superseded by robustness/)
│   └── human_labels/           blind human-labelling tool (answer key is NOT in git)
├── results/                    early pilot results
├── data/benchmark.csv          small pilot benchmark
└── src/matching.py             early baseline matcher
```

---

## Quick start

**1. Reproduce every table from the stored scores** (CPU only, no GPU, about 30–60 minutes):
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r robustness/code/requirements.txt
cd robustness
python analysis/analyze_aws.py results/scores results/analysis   # main tables + significance tests
python analysis/metrics_full.py                                   # nDCG, tie-aware MRR/P@5, top-3 rates
python analysis/analyze_unseen.py                                 # unseen-attack table
python analysis/resume_only.py                                    # job-agnostic floors
python analysis/analyze_llm.py results/llm/Qwen2.5-7B-Instruct    # Paper 3 LLM results
python analysis/fig_frontier.py                                   # accuracy–robustness figure
```

**2. Re-run the experiments from scratch** (one NVIDIA A10G or larger, about 10–14 h): see [`robustness/README.md`](robustness/README.md) and [`robustness/code/README_AWS.md`](robustness/code/README_AWS.md).

The dataset downloads automatically from Hugging Face on first use. Nothing large needs to be committed.

---

## Not in this repository (on purpose)

| Item | Why | How to get it |
|---|---|---|
| Fine-tuned model weights (45 models, ~20 GB) | Too large for git | Re-train with `robustness/code/run_aws.sh` |
| `data/real_resume_job_pairs.csv`, `results/all_matching_scores.csv` (~220 MB each) | Over GitHub's 100 MB limit | Re-downloaded / regenerated by the scripts |
| Human-labelling answer key | Annotators must not see it | Kept locally by the corresponding author |
| AWS keys and `.pem` files | Secrets | Never stored in the repository |

---

## Ethics and AI use

The dataset is public. This repository stores only job and resume IDs and model scores, never resume or job texts. Keyword-stuffing attacks are studied to measure and defend screening systems, not to help applicants game them. AI tools were used to help write analysis code and draft text. The authors checked every result against the stored outputs and take full responsibility for the content.

## Citation

If you use this code, please cite Paper 1 (citation will be added once it is published).

## License

To be added by the authors (see `PUSH_CHECKLIST.md`).
