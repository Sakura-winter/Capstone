#!/bin/bash
# Paper 1: ConFit v2-style baseline (HyRE + RUM), compared with our fine-tuned e5 on the fold-0 test set.
# Run AFTER run_tc.sh (it reuses runs/e5-base-v2_standard_s1_f0). ~1.5 h on g5.xlarge.
# Start: nohup bash ~/paper1_tc/run_confit.sh > /dev/null 2>&1 &     Watch: tail -f ~/paper1_tc/run_confit.log
cd "$(dirname "$(readlink -f "$0")")"; HERE=$(pwd)
( sleep 14400 && { echo "=== 4-hour safety stop $(date)" >> run_confit.log; sudo shutdown -h now; } ) &
exec >> run_confit.log 2>&1
nvidia-smi > /dev/null 2>&1 || { echo "NO GPU FOUND. Stopping."; sudo shutdown -h now; exit 1; }
source /opt/pytorch/bin/activate 2>/dev/null || true
if ! python -c "import common, finetune, confit_lite, sentence_transformers, transformers; print('imports OK')"; then
  echo "=== PRE-FLIGHT FAILED. Instance NOT stopped."; pkill -f "sleep 14400"; exit 1; fi
[ -d runs/e5-base-v2_standard_s1_f0/model ] || echo "WARNING: standard fine-tuned model missing (run run_tc.sh first); comparison will lack it"
echo "=== START $(date)"
export HYRE_FILE=$HERE/hyre.csv
python confit_lite.py hyre --llm Qwen/Qwen2.5-7B-Instruct --batch 16 --max_new 220; echo "=== HyRE exit=$? $(date)"
rm -rf ~/.cache/huggingface/hub/models--Qwen*
python confit_lite.py train --variant hyre --model intfloat/e5-base-v2 --seed 1 --fold 0 --out_root runs_confit_hyre; echo "=== train HyRE exit=$? $(date)"
RUM_FROM=runs_confit_hyre/e5-base-v2_standard_s1_f0/model python confit_lite.py train --variant rum --model intfloat/e5-base-v2 --seed 1 --fold 0 --out_root runs_confit_rum; echo "=== train RUM exit=$? $(date)"
M=$(ls -d runs/e5-base-v2_standard_s1_f0/model runs_confit_hyre/e5-base-v2_standard_s1_f0/model runs_confit_rum/e5-base-v2_standard_s1_f0/model 2>/dev/null)
if [ -z "$M" ]; then echo "=== NO MODELS. Instance NOT stopped."; pkill -f "sleep 14400"; exit 1; fi
python p1_extra.py --models $M --hyre hyre.csv --out results_confit; echo "=== EVAL exit=$? $(date)"
rm -f ~/results_confit.zip && zip -qr ~/results_confit.zip results_confit hyre.csv run_confit.log runs_confit_*/*/config.json
echo "=== ALL DONE -> ~/results_confit.zip; stopping"; sudo shutdown -h now
