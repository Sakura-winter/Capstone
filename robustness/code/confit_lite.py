"""ConFit v2-style baseline (our re-implementation; the original has no released weights and uses the OpenAI API).
 HyRE: an open LLM (Qwen2.5-7B-Instruct) writes a short hypothetical 'ideal candidate' resume for every job;
       the job side becomes  <hypothetical resume> + <job posting>  (as in ConFit v2), in training and scoring.
 RUM : runner-up mining: a first HyRE model ranks each training job's candidates; the highest-ranked
       candidate that is not high-fit becomes the hard negative.
Stages:  python confit_lite.py hyre   [--llm Qwen/Qwen2.5-7B-Instruct] [--limit_jobs N]
         python confit_lite.py train  --variant hyre|rum  [finetune options...]"""
import os, sys, argparse, numpy as np, pandas as pd, torch
import common
HYRE = os.environ.get("HYRE_FILE", "hyre.csv")
PROMPT = ("Write a realistic resume (plain text, about 150 words) of an ideal candidate for the job posting below. "
          "Include a short summary, key skills and relevant experience. Do not include contact details.\n\nJOB POSTING:\n{job}")

def gen_hyre(a):
    from transformers import AutoTokenizer, AutoModelForCausalLM
    df = common.load("main"); jobs = df.drop_duplicates("job_id")[["job_id", "job_description"]]
    if a.ids: jobs = jobs[jobs.job_id.astype(str).isin(set(open(a.ids).read().split()))]
    if a.limit_jobs: jobs = jobs.head(a.limit_jobs)
    done = pd.read_csv(HYRE, dtype={"job_id": str}) if os.path.exists(HYRE) else pd.DataFrame(columns=["job_id", "hyre"])
    todo = jobs[~jobs.job_id.astype(str).isin(set(done.job_id))]
    print(f"HyRE: {len(done)} done, {len(todo)} to generate", flush=True)
    if not len(todo): return
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(a.llm); tok.padding_side = "left"
    tok.pad_token = tok.pad_token or tok.eos_token
    m = AutoModelForCausalLM.from_pretrained(a.llm, dtype=torch.bfloat16 if dev == "cuda" else torch.float32, device_map=dev).eval()
    def ids(j):
        j = tok.decode(tok(str(j), add_special_tokens=False).input_ids[:1200])   # clip very long postings
        return tok.apply_chat_template([{"role": "user", "content": PROMPT.format(job=j)}], tokenize=False, add_generation_prompt=True)
    for s in range(0, len(todo), a.batch):
        part = todo.iloc[s:s + a.batch]
        enc = tok([ids(j) for j in part.job_description], return_tensors="pt", padding=True, add_special_tokens=False).to(dev)
        with torch.no_grad():
            out = m.generate(**enc, max_new_tokens=a.max_new, do_sample=False, pad_token_id=tok.pad_token_id)
        txt = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        pd.DataFrame({"job_id": part.job_id.astype(str), "hyre": [t.strip() for t in txt]}).to_csv(
            HYRE, mode="a", header=not os.path.exists(HYRE), index=False)
        print(f"  HyRE {s + len(part)}/{len(todo)}", flush=True)

def patched_load(orig):
    H = pd.read_csv(HYRE, dtype={"job_id": str}).drop_duplicates("job_id").set_index("job_id").hyre
    def load(which="main", **kw):
        df = orig(which, **kw)
        if which == "main":
            h = df.job_id.astype(str).map(H)
            df = df[h.notna()].copy(); df["job_description"] = h[h.notna()] + "\n\n" + df.job_description.astype(str)
        return df
    return load

def train(variant, rest):
    import finetune
    common.load = patched_load(common.load)          # job side = HyRE + posting
    if variant == "rum":
        first = os.environ.get("RUM_FROM")           # path to the HyRE model (first stage)
        from sentence_transformers import SentenceTransformer
        enc_m = SentenceTransformer(first); enc_m.max_seq_length = 512
        orig_bp = finetune.build_pairs
        def build_pairs(tr, variant_, seed, top_terms):
            P = orig_bp(tr, "standard", seed, top_terms)            # same positives as standard
            jobs = list(dict.fromkeys(tr.job_description)); JE = dict(zip(jobs, enc_m.encode(["query: " + j for j in jobs], batch_size=32, normalize_embeddings=True)))
            cand = tr[tr.relevance < 2]
            RE = enc_m.encode(["passage: " + r for r in cand.resume_text_clean], batch_size=32, normalize_embeddings=True, show_progress_bar=True)
            cand = cand.assign(s=[float(e @ JE[j]) for e, j in zip(RE, cand.job_description)])
            runner = cand.sort_values("s", ascending=False).drop_duplicates("job_description").set_index("job_description").resume_text_clean
            got = P.anchor.map(runner); n_m = int(got.notna().sum())
            P.loc[got.notna(), "negative"] = got[got.notna()]; P.loc[got.notna(), "src"] = "runner_up"
            print(f"RUM: runner-up negatives for {n_m} of {len(P)} triplets", flush=True); return P
        finetune.build_pairs = build_pairs
    sys.argv = ["finetune.py", "--variant", "standard"] + rest
    finetune.main()

if __name__ == "__main__":
    if sys.argv[1] == "hyre":
        ap = argparse.ArgumentParser(); ap.add_argument("stage"); ap.add_argument("--llm", default="Qwen/Qwen2.5-7B-Instruct")
        ap.add_argument("--limit_jobs", type=int, default=0); ap.add_argument("--ids", default="", help="debug: file of job ids"); ap.add_argument("--batch", type=int, default=8); ap.add_argument("--max_new", type=int, default=220)
        gen_hyre(ap.parse_args())
    elif sys.argv[1] == "train":
        v = sys.argv[sys.argv.index("--variant") + 1]; rest = [x for i, x in enumerate(sys.argv[2:]) if x != "--variant" and sys.argv[2:][i - 1] != "--variant"]
        train(v, rest)
