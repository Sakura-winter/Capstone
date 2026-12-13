# One more short run: keyword-stuffing check (about 20–40 minutes, no training)

Thank you for the first run. One part of it needs to be repeated: the attack test.
The models only read the first 512 tokens of a résumé. In the first run the stuffed keywords were
added at the END of the résumé, so for long résumés the model never saw them. This run adds them at the
start as well, so we measure the attack properly.

**You do NOT train again.** You only need the `runs/` folder from your first run, still on your laptop.

1. Put `attack_v2.py` into the same `finetune` folder you used last time (next to `evaluate.py` and the `runs` folder).
2. Open the black window in that folder as before (address bar → `cmd` → Enter).
3. Run it for **each fold you trained**, one after the other:
```
python attack_v2.py --fold 0
python attack_v2.py --fold 1
```
(Use your own fold numbers. Whoever trained fold 0 also gets the held-out set automatically.)

4. Each run ends with `DONE` and creates `attack_v2_fold<N>.zip`. Send every zip to Sumit on WhatsApp as a **Document**.

If it says `No trained models found`, you are in the wrong folder, or the `runs` folder was deleted.
In that case tell Sumit which fold it was. That fold has to be trained again with
`python run_fold.py --fold N --seeds 1`, and then this script run afterwards.
