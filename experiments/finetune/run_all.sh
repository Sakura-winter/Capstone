#!/usr/bin/env bash
# Full experiment: 5-fold CV over jobs x {standard, robust} x 3 seeds, then evaluation.
# Runs on a single GPU (RTX 4050 6GB: use --batch 8; A10G 24GB: --batch 32).
set -euo pipefail
MODEL=${MODEL:-intfloat/e5-base-v2}
BATCH=${BATCH:-16}
for fold in 0 1 2 3 4; do
  for variant in standard robust; do
    for seed in 1 2 3; do
      python finetune.py --model "$MODEL" --variant $variant --seed $seed --fold $fold --batch $BATCH
    done
  done
  NAME=$(basename "$MODEL")
  python evaluate.py --sets test --fold $fold \
    --models "$MODEL" runs/${NAME}_standard_s{1,2,3}_f$fold/model runs/${NAME}_robust_s{1,2,3}_f$fold/model \
    --bases "$MODEL" $(printf "$MODEL %.0s" 1 2 3 4 5 6)
done
# held-out set: evaluate fold-0 models (trained without any held-out data)
NAME=$(basename "$MODEL")
python evaluate.py --sets heldout --models "$MODEL" runs/${NAME}_standard_s{1,2,3}_f0/model runs/${NAME}_robust_s{1,2,3}_f0/model \
  --bases "$MODEL" $(printf "$MODEL %.0s" 1 2 3 4 5 6)
