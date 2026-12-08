# Paper 1 + Paper 3 - AWS run (one GPU: g6.xlarge or g5.xlarge, Ubuntu Deep Learning AMI)

What it does (about 10-14 hours, resumable, the machine stops itself at the end):
1. **train**: e5-base-v2, 5 folds x 3 seeds x {standard, robust, robust_inside} = 45 short trainings
2. **eval**: every model on its test fold (+ held-out set with fold-0 models); saves raw scores for
   all candidates and for stuffed resumes (append / prepend / inside)
3. **llm**: Qwen2.5-7B-Instruct as a screener on all pairs (plain and defended prompt), then the
   keyword-stuffing and hidden-instruction attacks

## Start
On your Mac (Terminal), with the key file in Downloads:
    chmod 400 ~/Downloads/paper1-key.pem
    scp -i ~/Downloads/paper1-key.pem ~/Downloads/aws_run.zip ubuntu@<PUBLIC-IP>:~
    ssh -i ~/Downloads/paper1-key.pem ubuntu@<PUBLIC-IP>
On the server:
    sudo apt-get install -y -qq unzip tmux >/dev/null
    unzip -o aws_run.zip && cd aws_run
    tmux new -s run
    bash run_aws.sh
Leave it running: press Ctrl-b, then d. You can close the laptop.

## Check progress (any time)
    ssh -i ~/Downloads/paper1-key.pem ubuntu@<PUBLIC-IP>
    tmux attach -t run          # watch it (leave again with Ctrl-b, d)
    cat ~/aws_run/logs/timing.txt
Send the first lines of timing.txt to Claude after the first 2-3 trainings.

## When it is finished
The instance stops itself. Start it again in the EC2 console (the IP changes), then on your Mac:
    scp -i ~/Downloads/paper1-key.pem ubuntu@<NEW-IP>:~/results_aws.tar.gz ~/Downloads/
Then TERMINATE the instance in the console (a stopped instance still pays for its disk).
Partial results can be downloaded the same way at any time.
