#!/bin/bash
# Re-runs Paper 3's MAIN Qwen experiment one prompt at a time (exact), then stops the instance.
# Only needed if compare_batched_exact.py shows the batched main results differ. ~5-6 h on g5.xlarge.
# Start:  nohup bash ~/gpu_extra/run_main_exact.sh > /dev/null 2>&1 &     Watch: tail -f ~/gpu_extra/run_exact.log
cd "$(dirname "$(readlink -f "$0")")"
( sleep 28800 && { echo "=== 8-hour safety stop $(date)" >> run_exact.log; sudo shutdown -h now; } ) &
exec >> run_exact.log 2>&1
nvidia-smi > /dev/null 2>&1 || { echo "NO GPU FOUND. Stopping."; sudo shutdown -h now; exit 1; }
source /opt/pytorch/bin/activate 2>/dev/null || true
if ! python -c "import llm_screen, common, evaluate; print('imports OK')"; then
  echo "=== PRE-FLIGHT FAILED. Instance NOT stopped."; pkill -f "sleep 28800"; exit 1; fi
echo "=== START $(date)"
python llm_screen.py --stage attack --exact --out results_exact; R1=$?
python llm_screen.py --stage clean  --exact --out results_exact; R2=$?
echo "=== END attack=$R1 clean=$R2 $(date)"
if [ "$R1" != 0 ] && [ "$R2" != 0 ]; then echo "=== BOTH FAILED. Instance NOT stopped."; pkill -f "sleep 28800"; exit 1; fi
rm -f ~/results_exact.zip && zip -qr ~/results_exact.zip results_exact run_exact.log
echo "=== ALL DONE -> ~/results_exact.zip; stopping"; sudo shutdown -h now
