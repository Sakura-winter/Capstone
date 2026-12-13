"""Run ONE fold of the experiment on this computer (Windows, Linux or Mac).

  python run_fold.py --fold 0            # fold number given to you (0-4)
  python run_fold.py --fold 0 --seeds 1  # faster: one seed instead of three
At the end it creates  results_fold<N>.zip  -> send that file back.
"""
import argparse, subprocess, sys, os, time, zipfile, glob, torch

ap = argparse.ArgumentParser()
ap.add_argument("--fold", type=int, required=True)
ap.add_argument("--seeds", type=int, default=3)
ap.add_argument("--model", default="intfloat/e5-base-v2")
ap.add_argument("--batch", type=int, default=0, help="0 = choose from GPU memory")
ap.add_argument("--smoke", action="store_true", help="tiny test run (2-3 minutes)")
a = ap.parse_args()

if torch.cuda.is_available():
    gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"GPU: {torch.cuda.get_device_name(0)} ({gb:.1f} GB)")
    batch = a.batch or (8 if gb < 7 else 16)
else:
    print("WARNING: no NVIDIA GPU found by PyTorch. Training will be very slow. See the guide, step 2.")
    batch = a.batch or 4
model, py, t0 = a.model, sys.executable, time.time()
extra = ["--epochs", "1", "--max_len", "128", "--limit_jobs", "30"] if a.smoke else []
if a.smoke: model = "intfloat/e5-small-v2"
name = model.split("/")[-1]
runs = []
for variant in ["standard", "robust"]:
    for seed in range(1, a.seeds + 1):
        print(f"\n=== training {variant} seed {seed} (fold {a.fold}) ===", flush=True)
        subprocess.run([py, "finetune.py", "--model", model, "--variant", variant, "--seed", str(seed),
                        "--fold", str(a.fold), "--batch", str(batch)] + extra, check=True)
        runs.append(f"runs/{name}_{variant}_s{seed}_f{a.fold}/model")
print("\n=== evaluating ===", flush=True)
sets = ["test"] + (["heldout"] if a.fold == 0 else [])
subprocess.run([py, "evaluate.py", "--fold", str(a.fold), "--sets", *sets, "--models", model, *runs,
                "--bases", *([model] * (len(runs) + 1))], check=True)
zname = f"results_fold{a.fold}{'_smoke' if a.smoke else ''}.zip"
with zipfile.ZipFile(zname, "w") as z:
    for f in glob.glob("results/*.csv") + glob.glob("runs/*/config.json"): z.write(f)
print(f"\nDONE in {(time.time()-t0)/60:.0f} min.  Send this file back:  {os.path.abspath(zname)}")
