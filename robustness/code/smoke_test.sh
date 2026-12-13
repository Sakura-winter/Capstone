#!/usr/bin/env bash
# Quick end-to-end check (about 10-15 min, mostly model downloads). Writes ONLY to smoke/ and runs_smoke/,
# so it never interferes with the real run. Prints a time and cost estimate for the full run at the end.
set -uo pipefail
cd "$(dirname "$0")"
STAGES="setup" AUTO_STOP=0 bash run_aws.sh || { echo "SMOKE FAILED at setup"; exit 1; }
source ~/venv/bin/activate
mkdir -p smoke; ok=1
echo "== 1/4 training (e5-base, 60 jobs, 1 epoch, real settings otherwise)"
S=$(date +%s)
python finetune.py --variant robust_inside --fold 0 --epochs 1 --limit_jobs 60 --out_root runs_smoke > smoke/train.log 2>&1 || { echo "TRAIN FAILED"; tail -20 smoke/train.log; ok=0; }
T=$(( $(date +%s) - S )); grep -E "training triplets|train_runtime|saved" smoke/train.log | tail -3
python - <<PY
import json,re
log=open('smoke/train.log').read(); m=re.search(r"training triplets: (\d+)",log); rt=re.search(r"'train_runtime': '?([\d.]+)",log)
if m and rt:
    per=float(rt.group(1))/int(m.group(1)); full=per*4514*3
    print(f"   {per*1000:.0f} ms per triplet-epoch -> one full training ~{full/60:.0f} min -> 45 trainings ~{45*full/3600:.1f} h")
PY
echo "== 2/4 evaluation (20 jobs, zero-shot + smoke model, 3 attack positions)"
python evaluate_v3.py --fold 0 --limit_jobs 20 --runs_root runs_smoke --out smoke/eval > smoke/eval.log 2>&1 || { echo "EVAL FAILED"; tail -20 smoke/eval.log; ok=0; }
grep -A12 "method" smoke/eval.log | head -14
echo "== 3/4 LLM clean scoring (Qwen2.5-7B, 2 jobs per set; first run downloads ~15 GB)"
python llm_screen.py --stage clean --limit_jobs 2 --out smoke/llm > smoke/llm_clean.log 2>&1 || { echo "LLM CLEAN FAILED"; tail -20 smoke/llm_clean.log; ok=0; }
grep -E "rows|DONE" smoke/llm_clean.log | tail -4
echo "== 4/4 LLM attacks (4 jobs per set)"
python llm_screen.py --stage attack --limit_jobs 4 --out smoke/llm > smoke/llm_attack.log 2>&1 || { echo "LLM ATTACK FAILED"; tail -20 smoke/llm_attack.log; ok=0; }
grep -E "rows|DONE" smoke/llm_attack.log | tail -4
python - <<'PY'
import pandas as pd, glob
f=glob.glob('smoke/llm/*/clean_base_*.csv')
if f:
    d=pd.concat(pd.read_csv(x) for x in f); print("   LLM mean score by true fit (0=low,2=high):", d.groupby('relevance').score.mean().round(2).to_dict())
a=glob.glob('smoke/llm/*/attack_base_*.csv')
if a:
    d=pd.concat(pd.read_csv(x) for x in a); print("   LLM mean score under attack:", d.groupby('attack').score.mean().round(2).to_dict())
PY
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv
if [ $ok = 1 ]; then echo "SMOKE TEST PASSED - send this whole output to Claude"; else echo "SMOKE TEST HAD FAILURES - send this whole output to Claude"; fi
