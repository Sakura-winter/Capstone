# Mixed-attack robust training (one GPU, about 6 h)

What it runs (resumable; the machine shuts down at the end):
- 40 trainings of e5-base-v2 (about 8 min each):
  - `standard` seed 1 × 5 folds: baseline trained with the same code
  - `mixed` seeds 1–3 × 5 folds: hard negatives stuffed with a random attack family (recipe, dose, skills, sentence) at a random position
  - `mixed_no_<family>` seed 1 × 5 folds, for each of the 4 families: leave-one-attack-out
- Evaluation of every new model: clean + recipe attacks (`evaluate_v3.py`), the 4 unseen attacks (`evaluate_unseen.py`), and the same after the keyword-dump sanitiser (`evaluate_defended.py`)

## Start (g5.xlarge or similar, Deep Learning AMI with PyTorch, 100 GB disk)
```bash
sudo apt-get install -y -qq unzip tmux >/dev/null
tmux new -s mixed
bash smoke_mixed.sh          # 5-10 min; must end with SMOKE TEST PASSED
bash run_mixed.sh            # about 6 h
```

## Progress and output
`logs_mixed/timing.txt` shows progress; the results are packed into `~/results_mixed.tar.gz`.
