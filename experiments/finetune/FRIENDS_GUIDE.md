# Help run one part of our experiment (about 1–2 hours of your laptop's GPU)

You only need: a laptop with an NVIDIA GPU (RTX 3050/4050/3060/3070…), charger plugged in, and internet.
Sumit will tell you your **fold number** (0, 1, 2, 3 or 4).

## 1. Install Python (skip if you already have Python 3.10–3.12)
Download Python 3.11 from https://www.python.org/downloads/ and run the installer.
**Tick "Add python.exe to PATH"** on the first screen, then click Install Now.

## 2. Install the tools (one time, ~5 minutes)
1. Unzip `finetune.zip` (right-click → Extract All).
2. Open the extracted `finetune` folder, click the address bar at the top, type `cmd` and press Enter. A black window opens.
3. Paste these two lines, one at a time, pressing Enter after each:
```
pip install torch --index-url https://download.pytorch.org/whl/cu124
pip install -r requirements.txt
```
4. Check the GPU is found:
```
python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```
It must print `True` and your GPU name. If it prints `False`, update your NVIDIA driver
(GeForce Experience or nvidia.com/drivers), restart, and try again.

## 3. Quick test (~3 minutes)
```
python run_fold.py --fold 0 --smoke
```
If it ends with `DONE`, everything works.

## 4. The real run (use YOUR fold number)
Before starting: Settings → System → Power → set **Sleep: Never** (while plugged in), and keep the charger connected.
```
python run_fold.py --fold YOUR_FOLD_NUMBER
```
Leave the window open until it prints `DONE`. You can use the laptop for light things (browser) meanwhile, not games.
If Sumit says time is short, use `--seeds 1` at the end (3x faster).

## 5. Send the result
It creates a file called `results_foldN.zip` in the same folder (a few hundred KB).
Send it to Sumit on WhatsApp as a **Document**. That's it — thank you!

If anything shows a red error, take a screenshot of the black window and send it to Sumit.
