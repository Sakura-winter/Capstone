# Option 3 - mixed-attack robust training (AWS, one GPU, about 6 h, about USD 6)

What it runs (all resumable, the machine stops itself at the end):
- 40 trainings of e5-base-v2 (about 8 min each):
  - `standard` seed 1 x 5 folds: baseline trained with the same code
  - `mixed` seeds 1-3 x 5 folds: hard negatives stuffed with a random attack family
    (recipe, dose, skills, sentence) at a random position
  - `mixed_no_<family>` seed 1 x 5 folds, for each of the 4 families: leave-one-attack-out
- Evaluation of every new model: clean + recipe attacks (`evaluate_v3.py`), the 4 unseen attacks
  (`evaluate_unseen.py`), and the same after the keyword-dump sanitiser (`evaluate_defended.py`)

## Start (fresh instance: g5.xlarge, Deep Learning AMI with PyTorch, 100 GB disk)
On your Mac:
    scp -i ~/Downloads/paper1-key.pem ~/Downloads/aws_mixed.zip ubuntu@<PUBLIC-IP>:~
    ssh -i ~/Downloads/paper1-key.pem ubuntu@<PUBLIC-IP>
On the server:
    sudo apt-get install -y -qq unzip tmux >/dev/null
    unzip -o aws_mixed.zip -d aws_mixed && cd aws_mixed
    tmux new -s mixed
    bash smoke_mixed.sh          # 5-10 min; must end with SMOKE TEST PASSED
    bash run_mixed.sh            # about 6 h
Detach with Ctrl-b then d. You can close the laptop.

## Check progress
    ssh -i ~/Downloads/paper1-key.pem ubuntu@<PUBLIC-IP>
    cat ~/aws_mixed/logs_mixed/timing.txt

## When it is finished
Start the instance again (new IP), then on your Mac:
    scp -i ~/Downloads/paper1-key.pem ubuntu@<NEW-IP>:~/results_mixed.tar.gz ~/Downloads/
Send the file to Claude, and TERMINATE the instance only after Claude confirms the files are complete.
