#!/bin/bash
# Paper 3 GPU run: Qwen2.5-7B, Granite-3.1-8B, Gemma 4, one after another.
# When everything is done it makes ~/results_variants.zip and STOPS the instance.
# Safety: a 7-hour timer stops the instance whatever happens (the run resumes where it left off if started again).
# Start it with:   nohup bash run_all.sh > /dev/null 2>&1 &
# Watch it with:   tail -f ~/gpu_extra/run.log
cd "$(dirname "$(readlink -f "$0")")"
( sleep 25200 && { echo "=== 7-hour safety stop $(date)" >> run.log; sudo shutdown -h now; } ) &
exec >> run.log 2>&1
nvidia-smi > /dev/null 2>&1 || { echo "NO GPU FOUND - wrong instance type or AMI. Stopping."; sudo shutdown -h now; exit 1; }
echo "=== RUN START $(date)"
source /opt/pytorch/bin/activate 2>/dev/null || source /opt/conda/bin/activate pytorch 2>/dev/null || true
python -m pip install -q -U "transformers>=5.27" accelerate pandas scipy scikit-learn sentence-transformers datasets huggingface_hub
nvidia-smi
# pre-flight: every import must work, else keep the instance RUNNING (no shutdown) so it can be fixed
if ! python -c "import llm_variants, llm_screen, common, evaluate, finetune; print('imports OK')"; then
  echo "=== PRE-FLIGHT FAILED: imports missing. Instance NOT stopped. Fix and rerun."; pkill -f "sleep 25200"; exit 1; fi
python -c "import torch,transformers;print('torch',torch.__version__,'transformers',transformers.__version__,'cuda',torch.cuda.is_available())"
# Gemma 4 12B needs ~48 GB GPU. On a 24 GB GPU (g5.xlarge / g6.xlarge) use Gemma 4 E4B (8B total, fits in bf16).
GPU_MB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
if [ "${GPU_MB:-0}" -gt 40000 ]; then GEMMA=google/gemma-4-12B-it; else GEMMA=google/gemma-4-E4B-it; fi
echo "GPU memory ${GPU_MB} MB -> using $GEMMA"
MODELS="${MODELS:-Qwen/Qwen2.5-7B-Instruct ibm-granite/granite-3.1-8b-instruct $GEMMA}"   # e.g. MODELS=gemma to run only Gemma
[ "$MODELS" = "gemma" ] && MODELS=$GEMMA
echo "models: $MODELS"
for M in $MODELS; do
  echo "=== START $M $(date)"
  python llm_variants.py --model $M; RC=$?
  echo "=== END $M exit=$RC $(date)"
  [ "$RC" = 0 ] && OK=$((OK+1))
  rm -rf ~/.cache/huggingface/hub/models--*      # free disk for the next model
done
if [ "${OK:-0}" = 0 ]; then echo "=== ALL MODELS FAILED. Instance NOT stopped, so it can be fixed."; pkill -f "sleep 25200"; exit 1; fi
cp run.log results_variants/ 2>/dev/null
rm -f ~/results_variants.zip && (cd ~/gpu_extra && zip -qr ~/results_variants.zip results_variants run.log)
echo "=== ALL DONE $(date) -> ~/results_variants.zip; stopping instance"
sudo shutdown -h now
