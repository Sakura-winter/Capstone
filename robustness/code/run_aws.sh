#!/usr/bin/env bash
# Paper 1 - full AWS run on one GPU (g5.xlarge, NVIDIA A10G 24 GB).
# Run inside tmux:   tmux new -s run   then   bash run_aws.sh
# Safe to restart: finished trainings / evaluations / LLM chunks are skipped.
# By default the machine shuts itself down (STOP, not delete) when everything is finished.
#   STAGES="train eval llm" (default) - run a subset with e.g.  STAGES="eval llm" bash run_aws.sh
#   AUTO_STOP=0 bash run_aws.sh       - do not shut down at the end
set -uo pipefail
cd "$(dirname "$0")"
STAGES=${STAGES:-"setup train eval llm"}
AUTO_STOP=${AUTO_STOP:-1}
LOG=logs; mkdir -p $LOG results
stamp() { date "+%Y-%m-%d %H:%M:%S"; }
pack() { tar czf ~/results_aws.tar.gz results logs runs/*/config.json 2>/dev/null; echo "[$(stamp)] results packed -> ~/results_aws.tar.gz"; }
has() { [[ " $STAGES " == *" $1 "* ]]; }

if has setup; then
  echo "[$(stamp)] setup"
  nvidia-smi || { echo "No GPU visible - wrong instance type or AMI."; exit 1; }
  if [ ! -d ~/venv ]; then
    if [ -x /opt/pytorch/bin/python ]; then
      # Deep Learning AMI: reuse its GPU-ready PyTorch (no big download, matching CUDA)
      /opt/pytorch/bin/python -m venv --system-site-packages ~/venv
    else
      python3 -m venv ~/venv || { sudo apt-get update -qq && sudo apt-get install -y -qq python3-venv && python3 -m venv ~/venv; }
    fi
  fi
  source ~/venv/bin/activate
  pip install -q --upgrade pip
  python -c "import torch" 2>/dev/null || pip install -q "torch>=2.6"
  pip install -q -r requirements.txt || pip install -q sentence-transformers transformers accelerate datasets huggingface_hub scikit-learn pandas scipy
  python -c "import torch; assert torch.cuda.is_available(), 'CUDA not available'; print('GPU:', torch.cuda.get_device_name(0))" || exit 1
  python -c "import common; print('main rows', len(common.load('main')), '| held-out rows', len(common.load('heldout')))" || exit 1
fi
source ~/venv/bin/activate

if has train; then
  # 1) standard + robust, 3 seeds x 5 folds  2) robust_inside, 3 seeds x 5 folds
  for VARIANTS in "standard robust" "robust_inside"; do
    for SEED in 1 2 3; do for FOLD in 0 1 2 3 4; do for V in $VARIANTS; do
      N=e5-base-v2_${V}_s${SEED}_f${FOLD}
      if [ -f runs/$N/model/config.json ]; then continue; fi
      echo "[$(stamp)] train $N"; S=$(date +%s)
      python finetune.py --model intfloat/e5-base-v2 --variant $V --seed $SEED --fold $FOLD > $LOG/train_$N.log 2>&1 \
        || { echo "FAILED $N - see $LOG/train_$N.log"; tail -5 $LOG/train_$N.log; }
      echo "$N $(( $(date +%s) - S ))s" >> $LOG/timing.txt
    done; done; done
  done
  pack
fi

if has eval; then
  for FOLD in 0 1 2 3 4; do
    if [ -f results/summary_test_f$FOLD.csv ]; then continue; fi
    echo "[$(stamp)] evaluate fold $FOLD"; S=$(date +%s)
    python evaluate_v3.py --fold $FOLD > $LOG/eval_f$FOLD.log 2>&1 || { echo "FAILED eval fold $FOLD"; tail -5 $LOG/eval_f$FOLD.log; }
    echo "eval_f$FOLD $(( $(date +%s) - S ))s" >> $LOG/timing.txt
  done
  pack
fi

if has llm; then
  for ST in clean attack; do
    echo "[$(stamp)] LLM $ST"; S=$(date +%s)
    python llm_screen.py --stage $ST > $LOG/llm_$ST.log 2>&1 || { echo "FAILED llm $ST"; tail -5 $LOG/llm_$ST.log; }
    echo "llm_$ST $(( $(date +%s) - S ))s" >> $LOG/timing.txt
    pack
  done
fi

echo "[$(stamp)] ALL DONE"; pack
if [ "$AUTO_STOP" = "1" ]; then echo "Stopping the instance in 2 minutes (Ctrl-C to cancel)"; sleep 120; sudo shutdown -h now; fi
