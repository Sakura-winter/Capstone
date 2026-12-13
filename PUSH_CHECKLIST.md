# Push checklist

Complete these steps in order before you push. Everything has been prepared; nothing has been committed for you.

## 0. Make sure you are on the right branch
```bash
cd ~/capstone
git branch --show-current          # must print: sumit-features-experiments
```
Never push this work to `main` directly. Open a pull request later if the team wants it on `main`.

## 1. Secret scan: must return NOTHING
```bash
git status --porcelain --ignored | grep -Ei '\.pem|answer_key|\.env|credential|secret' | grep -v '^!!'
grep -rIlE 'AKIA[0-9A-Z]{16}|BEGIN (RSA|OPENSSH) PRIVATE KEY|aws_secret_access_key' \
     --exclude-dir=.git --exclude-dir=.venv --exclude=PUSH_CHECKLIST.md . 
```
If either command prints a file, **stop** and remove that file from the folder before continuing.
- The AWS `.pem` key lives in `~/Downloads`, not in this repo. Keep it that way.
- `experiments/human_labels/answer_key_DO_NOT_SHARE.csv` is git-ignored. Never force-add it.

## 1b. Human-label study: push only AFTER the annotators finish
`robustness/results/scores/*.csv` contain the dataset's AI labels (`relevance` column) next to every `resume_id`. If an annotator who is still labelling can open the repo, they could look up the answers. Either push after both annotators have returned their CSVs, or keep the repo private and do not give them access until then.

## 2. Check that big files are excluded
```bash
git status --porcelain | awk '{print $2}' | xargs -I{} du -sh "{}" 2>/dev/null | sort -h | tail -15
```
Nothing should be over 50 MB. The two 220 MB CSVs (`data/real_resume_job_pairs.csv`, `results/all_matching_scores.csv`) are ignored on purpose. GitHub rejects files over 100 MB.

## 3. Review the files you changed earlier
These tracked files have local edits that are not from today's work. Check that you want them:
```bash
git diff --stat experiments/accuracy.py experiments/test_embeddinggemma.py \
     results/baseline_scores.csv results/keyword_stuffing_batch.csv results/ranking_evaluation.csv
```

## 4. Stage, commit and push
```bash
git add .gitignore README.md PUSH_CHECKLIST.md robustness
git add experiments results data/benchmark.csv src requirements.txt   # earlier pilot work
git add paper/analysis paper2/review_data paper2/submission_SN_Computer_Science/Paper2_reference_verification.csv  # retained supporting data
git status                                  # read the list once more before committing
git commit -m "Add robustness experiments, results and Paper 1 source"
git push -u origin sumit-features-experiments
```

## 5. Before sharing the link
- [ ] **Visibility.** Keep the repository **private** until a paper is submitted. For SIGIR (double-blind) do **not** put the GitHub link in the submitted paper. Use an anonymous mirror (e.g. anonymous.4open.science) and add the real link only in the camera-ready version.
- [ ] **Manuscripts.** Paper source files and compiled PDFs are intentionally excluded from this branch; supporting data and experiment outputs remain.
- [ ] **License.** Add a `LICENSE` file. MIT is the usual choice for research code. The dataset keeps its own Hugging Face license, so do not relicense it.
- [ ] **Co-authors.** Tell the five co-authors that the repo exists and agree on who can push.
- [ ] **Paper 2.** The review data remains in `paper2/review_data/`. If the journal asks for code/data availability, link there.

## 6. Coming next (not yet in the repo)
- Defence experiments: skill-in-context coverage and stuffing filter (CPU).
- Mixed-attack robust training with leave-one-attack-out evaluation (GPU, ~5.5 h on AWS).
- Paper 3 draft (LLM screener under stuffing and prompt injection).

Housekeeping: `.git/stale-index-lock-claude` is a leftover lock file from preparing the repo. It is harmless; delete it with `rm .git/stale-index-lock-claude`.

When these are done, re-run step 1 (secret scan) before every push.
