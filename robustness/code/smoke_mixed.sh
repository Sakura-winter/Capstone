#!/usr/bin/env bash
# 5-10 minute check of the mixed-attack pipeline. Writes only to smoke_mixed/ and runs_smoke_mixed/.
set -uo pipefail
cd "$(dirname "$0")"
[ -d ~/venv ] || STAGES="setup" AUTO_STOP=0 bash run_aws.sh || { echo "SMOKE FAILED at setup"; exit 1; }
source ~/venv/bin/activate; mkdir -p smoke_mixed; ok=1
echo "== 1/3 train mixed + mixed_no_skills (60 jobs, 1 epoch)"
for V in mixed mixed_no_skills; do
  python finetune.py --variant $V --fold 0 --epochs 1 --limit_jobs 60 --out_root runs_smoke_mixed > smoke_mixed/train_$V.log 2>&1 \
    || { echo "TRAIN $V FAILED"; tail -15 smoke_mixed/train_$V.log; ok=0; }
  grep -E "training triplets|saved" smoke_mixed/train_$V.log | tail -2
done
echo "== 2/3 evaluate (20 jobs): clean + recipe, unseen, sanitised"
for STEP in evaluate_v3 evaluate_unseen evaluate_defended; do
  python $STEP.py --fold 0 --limit_jobs 20 --runs_root runs_smoke_mixed --out smoke_mixed/out > smoke_mixed/$STEP.log 2>&1 \
    || { echo "$STEP FAILED"; tail -15 smoke_mixed/$STEP.log; ok=0; }
done
ls smoke_mixed/out
echo "== 3/3 GPU"
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv
if [ $ok = 1 ]; then echo "SMOKE TEST PASSED - now run: bash run_mixed.sh"; else echo "SMOKE TEST HAD FAILURES - send this output to Claude"; fi
