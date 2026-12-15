import lib, numpy as np, pandas as pd, torch, time
from sentence_transformers import SentenceTransformer
torch.set_num_threads(2)
import os; h=lib.load(os.path.join(os.environ.get('DATA_DIR','data/hf'),'heldout_scraped/2026-10/pair_dataset_resume_first_jev-1.13_q1_cap10_minp0.6_rw50_pw30_unbalanced.csv'))
h['tfidf_score']=lib.tfidf(h); h['cov']=lib.coverage(h)
R=h.resume_text_clean.astype(str).tolist(); J=h.job_description.astype(str).tolist()
uj=list(dict.fromkeys(J)); 
t=time.time()
h=pd.read_pickle("heldout_scores.pkl")
t=time.time()
g=SentenceTransformer("google/embeddinggemma-2",device="cpu",model_kwargs={"torch_dtype":torch.float32},config_kwargs={"vision_config":None})
print('gemma max_seq_length',g.max_seq_length,flush=True)
er=g.encode(R,batch_size=4,normalize_embeddings=True,show_progress_bar=False); print('res done',time.time()-t,flush=True)
ej=dict(zip(uj,g.encode(uj,batch_size=4,normalize_embeddings=True)))
h['gemma_score']=[float(a@ej[j]) for a,j in zip(er,J)]; print('gemma',time.time()-t,flush=True)
h['hybrid_score']=0.5*h.gemma_score+0.5*h['cov']
h.to_pickle('heldout_scores.pkl'); print('saved')
