#!/usr/bin/env bash
# Option 3: mixed-attack robust training + leave-one-attack-out (LOO) + sanitiser defence for dense models.
# One GPU (g5.xlarge). About 6 h. Resumable. Stops the machine at the end (AUTO_STOP=0 to keep it running).
# Run inside tmux:   tmux new -s mixed   then   bash run_mixed.sh
#
# Trainings (40, ~8 min each), all saved under runs_mixed/:
#   standard  s1 x 5 folds   (baseline trained with identical code, needed for the sanitiser comparison)
#   mixed     s1-s3 x 5 folds
#   mixed_no_{recipe,dose,skills,sentence}  s1 x 5 folds   (leave-one-attack-out)
set -uo pipefail
cd "$(dirname "$0")"
AUTO_STOP=${AUTO_STOP:-1}
LOG=logs_mixed; RUNS=runs_mixed; OUT=results_mixed; mkdir -p $LOG $OUT
stamp() { date "+%Y-%m-%d %H:%M:%S"; }
pack() { tar czf ~/results_mixed.tar.gz $OUT $LOG $RUNS/*/config.json 2>/dev/null; echo "[$(stamp)] packed -> ~/results_mixed.tar.gz"; }

[ -d ~/venv ] || STAGES="setup" AUTO_STOP=0 bash run_aws.sh || exit 1
source ~/venv/bin/activate

train() {  # variant seed fold
  N=e5-base-v2_$1_s$2_f$3
  [ -f $RUNS/$N/model/config.json ] && return
  echo "[$(stamp)] train $N"; S=$(date +%s)
  python finetune.py --model intfloat/e5-base-v2 --variant $1 --seed $2 --fold $3 --out_root $RUNS > $LOG/train_$N.log 2>&1 \
    || { echo "FAILED $N"; tail -5 $LOG/train_$N.log; }
  echo "$N $(( $(date +%s) - S ))s" >> $LOG/timing.txt
}
# order: the most important models first, so a partial run is still useful
for F in 0 1 2 3 4; do train standard 1 $F; train mixed 1 $F; done
for V in mixed_no_recipe mixed_no_dose mixed_no_skills mixed_no_sentence; do for F in 0 1 2 3 4; do train $V 1 $F; done; done
for S in 2 3; do for F in 0 1 2 3 4; do train mixed $S $F; done; done
pack

for F in 0 1 2 3 4; do
  for STEP in evaluate_v3 evaluate_unseen evaluate_defended; do
    MARK=$OUT/.done_${STEP}_f$F; [ -f $MARK ] && continue
    echo "[$(stamp)] $STEP fold $F"; S=$(date +%s)
    python $STEP.py --fold $F --runs_root $RUNS --out $OUT > $LOG/${STEP}_f$F.log 2>&1 && touch $MARK \
      || { echo "FAILED $STEP fold $F"; tail -5 $LOG/${STEP}_f$F.log; }
    echo "${STEP}_f$F $(( $(date +%s) - S ))s" >> $LOG/timing.txt
  done
done
pack
echo "[$(stamp)] ALL DONE - download ~/results_mixed.tar.gz"
if [ "$AUTO_STOP" = "1" ]; then echo "Stopping the instance in 2 minutes (Ctrl-C to cancel)"; sleep 120; sudo shutdown -h now; fi
