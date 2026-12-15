#!/bin/bash
# Paper 1: fine-tuned e5-base (standard / robust / robust_inside, fold 0, seed 1) on the TalentCLEF 2026 Task A check.
# + extra robustness checks (p1_extra.py). ~1.5-2.5 h on g5.xlarge. Makes ~/results_tc.zip and stops the instance.
# Start: nohup bash ~/paper1_tc/run_tc.sh > /dev/null 2>&1 &      Watch: tail -f ~/paper1_tc/run_tc.log
cd "$(dirname "$(readlink -f "$0")")"; HERE=$(pwd)
( sleep 14400 && { echo "=== 4-hour safety stop $(date)" >> run_tc.log; sudo shutdown -h now; } ) &
exec >> run_tc.log 2>&1
nvidia-smi > /dev/null 2>&1 || { echo "NO GPU FOUND. Stopping."; sudo shutdown -h now; exit 1; }
source /opt/pytorch/bin/activate 2>/dev/null || true
python -m pip install -q -U "transformers>=5.27" accelerate pandas scipy scikit-learn sentence-transformers datasets huggingface_hub
if ! python -c "import common, evaluate, defences, evaluate_unseen, finetune, sentence_transformers; print('imports OK')"; then
  echo "=== PRE-FLIGHT FAILED. Instance NOT stopped."; pkill -f "sleep 14400"; exit 1; fi
echo "=== START $(date)"; OK=0
for V in standard robust robust_inside; do
  if [ -d runs/e5-base-v2_${V}_s1_f0/model ]; then echo "skip $V (done)"; OK=$((OK+1)); continue; fi
  python finetune.py --model intfloat/e5-base-v2 --variant $V --seed 1 --fold 0 && OK=$((OK+1)); echo "=== trained $V $(date)"
done
if [ "$OK" = 0 ]; then echo "=== ALL TRAININGS FAILED. Instance NOT stopped."; pkill -f "sleep 14400"; exit 1; fi
cd tc_eval && PAPER1_CODE=$HERE TC_ROOT=TaskA/development/en TC_OUT=results_ft python talentclef_eval.py $(ls -d $HERE/runs/e5-base-v2_*_s1_f0/model); RC=$?; cd ..
echo "=== EVAL exit=$RC $(date)"
python p1_extra.py --models $(ls -d $HERE/runs/e5-base-v2_*_s1_f0/model) --out results_extra; RX=$?
echo "=== EXTRA (robustness checks) exit=$RX $(date)"
rm -f ~/results_tc.zip && zip -qr ~/results_tc.zip tc_eval/results_ft results_extra run_tc.log runs/*/config.json
echo "=== ALL DONE -> ~/results_tc.zip; stopping"; sudo shutdown -h now
