# Paper 3 GPU run (Qwen2.5-7B, Granite-3.1-8B, Gemma 4 E4B)

## Machine
One NVIDIA GPU with at least 24 GB (tested on AWS g5.xlarge, A10G 24 GB; a 48 GB GPU such as an L40S also runs Gemma 4 12B), the Ubuntu "Deep Learning OSS Nvidia Driver AMI GPU PyTorch" image and about 150 GB of disk.

## Run
Copy this folder to the machine, then:
```bash
sudo apt-get install -y unzip zip >/dev/null
nohup bash run_all.sh > /dev/null 2>&1 &
tail -f run.log
```
`run_all.sh` installs the dependencies, checks the imports, runs `llm_variants.py` for each model, packs `~/results_variants.zip` and shuts the machine down. `MODELS=gemma bash run_all.sh` runs a single model.

For every model the log shows a self-check, `[self-check] ... max |batched - single|`. If it is 0.03 or more, the script switches that model to one prompt at a time, so batching cannot change its scores.
