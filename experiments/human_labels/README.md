# Human label check (Paper 1)

## For you (Sumit)
1. Send **only `resume_fit_labelling.html`** to the two annotators (e.g. Sushaant and Harshit) by WhatsApp, email or Google Drive.
   **Never send `answer_key_DO_NOT_SHARE.csv`.** It contains the AI labels, and the annotators must not see them.
2. Ask each annotator to work **alone**, without discussing the candidates with each other, and to send back the CSV the tool produces.
3. Put the two returned files in this folder and run:
   ```bash
   python analyze_labels.py labels_Sushaant_Verma.csv labels_Harshit_Mehta.csv
   ```
   It prints the agreement numbers for the paper and saves `human_label_results.csv`.

## For the annotators (copy this into your message)
> 1. Download the file `resume_fit_labelling.html` and double-click it. It opens in Chrome/Edge/Safari; no login and no internet needed.
> 2. Type your name and press **Start labelling**. Read the three rules on the first screen.
> 3. For each candidate, click **Low**, **Medium** or **High** (or press 1/2/3). It moves to the next one automatically.
> 4. Your work is saved automatically. Close it any time; open the same file **on the same computer and browser** to continue.
> 5. At the end, press **Finish & download** → **Download my labels (CSV)** and send me that file.
> Please work alone and don't use Google or AI tools. About 1 minute per candidate; 202 candidates in total, so do it in 3–4 sittings.

## What is in the sample
30 jobs (all 7 domains, roughly in proportion), with all 5–8 candidates of each job (202 pairs). Whole jobs were sampled so the
methods can also be re-ranked with human labels. Jobs were drawn at random (seed 2026) from those having all three fit levels.
