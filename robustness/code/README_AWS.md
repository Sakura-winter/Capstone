# Paper 1 (+ Paper 3 main run): GPU pipeline

Runs on one NVIDIA GPU (tested on AWS g5.xlarge, A10G 24 GB, with the Ubuntu Deep Learning AMI). The run is resumable and shuts the machine down when it finishes (about 10–14 hours).

1. **train**: e5-base-v2, 5 folds × 3 seeds × {standard, robust, robust_inside} = 45 short trainings
2. **eval**: every model on its test fold (+ held-out set with the fold-0 models); saves raw scores for all candidates and for stuffed resumes (append / prepend / inside)
3. **llm**: Qwen2.5-7B-Instruct as a screener on all pairs (base and defended prompt), then the keyword-stuffing and hidden-instruction attacks

## Start
Copy this folder to the machine, then:
```bash
sudo apt-get install -y -qq unzip tmux >/dev/null
tmux new -s run
bash smoke_test.sh     # ~5 min end-to-end check; must end with SMOKE TEST PASSED
bash run_aws.sh
```
Detach with Ctrl-b, then d.

## Progress
```bash
tmux attach -t run
cat logs/timing.txt
```

## Output
`~/results_aws.tar.gz` (per-pair scores, logs). Partial results can be copied at any time.
