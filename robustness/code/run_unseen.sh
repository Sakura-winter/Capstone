#!/usr/bin/env bash
# Unseen-attack evaluation of all 45 trained models (about 1 hour). Packs results and stops the machine.
# Run inside tmux:  tmux new -s unseen   then   bash run_unseen.sh
set -uo pipefail
cd "$(dirname "$0")"; source ~/venv/bin/activate; mkdir -p logs
for F in 0 1 2 3 4; do
  if [ -f results/attack_unseen_test_f$F.csv ]; then continue; fi
  echo "[$(date '+%H:%M:%S')] unseen attacks fold $F"; S=$(date +%s)
  python evaluate_unseen.py --fold $F > logs/unseen_f$F.log 2>&1 || { echo "FAILED fold $F"; tail -5 logs/unseen_f$F.log; }
  echo "unseen_f$F $(( $(date +%s) - S ))s" >> logs/timing.txt
done
tar czf ~/results_aws.tar.gz results logs runs/*/config.json 2>/dev/null
echo "[$(date '+%H:%M:%S')] DONE - results packed to ~/results_aws.tar.gz"
if [ "${AUTO_STOP:-1}" = "1" ]; then echo "Stopping the instance in 2 minutes (Ctrl-C to cancel)"; sleep 120; sudo shutdown -h now; fi
