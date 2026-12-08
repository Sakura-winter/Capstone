import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="/mnt/user-data/uploads/capstone/results/"
OUT="/home/claude/paper/figures/"
plt.rcParams.update({"font.family":"serif","font.size":9,"axes.spines.top":False,"axes.spines.right":False})
C={"TF-IDF":"#2b6cb0","MiniLM":"#c05621","EmbeddingGemma":"#6b46c1","Hybrid":"#2f855a"}
M=list(C)
# domain figure
d=pd.read_csv(R+"second_stage/domain_wise_performance.csv")
doms=d.groupby("job_domain").evaluated_jobs.first().sort_values(ascending=False).index
fig,ax=plt.subplots(figsize=(6.6,2.8))
w=0.2;x=np.arange(len(doms))
for i,m in enumerate(M):
    v=[d[(d.job_domain==k)&(d.method==m)].nDCG_at_5.iloc[0] for k in doms]
    ax.bar(x+(i-1.5)*w,v,w,label=m,color=C[m])
n=[d[d.job_domain==k].evaluated_jobs.iloc[0] for k in doms]
ax.set_xticks(x);short={"Backend developer":"Backend","System and IT":"System/IT","Frontend developer":"Frontend","Project manager":"Proj. mgr","Database Admin":"DB admin","Security and Cyber":"Security","Networking":"Networking"}
ax.set_xticklabels([f"{short[k]}\n(n={j})" for k,j in zip(doms,n)],fontsize=7)
ax.set_ylim(0.7,1.0);ax.set_ylabel("Mean nDCG@5");ax.legend(ncol=4,fontsize=7,frameon=False,loc="upper center",bbox_to_anchor=(0.5,1.15))
plt.tight_layout();plt.savefig(OUT+"domain_ndcg.pdf");plt.close()
# score distributions
s=pd.read_csv(R+"second_stage/score_distributions.csv")
fig,axs=plt.subplots(1,4,figsize=(6.6,2.0))
for ax,m in zip(axs,M):
    t=s[s.method==m].sort_values("relevance")
    ax.errorbar(t.relevance,t.mean_score,yerr=t.std_score,marker="o",color=C[m],capsize=2)
    ax.set_title(m,fontsize=8);ax.set_xticks([0,1,2]);ax.set_xticklabels(["low","med","high"])
axs[0].set_ylabel("Score (mean ± sd)")
plt.tight_layout();plt.savefig(OUT+"score_dist.pdf");plt.close()
# per-job difference histograms
p=pd.read_csv(R+"second_stage/per_job_performance.csv")
fig,axs=plt.subplots(1,2,figsize=(6.6,2.2),sharey=True)
for ax,(a,b) in zip(axs,[("Hybrid","EmbeddingGemma"),("Hybrid","TF-IDF")]):
    diff=p[a+"_nDCG"]-p[b+"_nDCG"]
    ax.hist(diff,bins=np.linspace(-0.6,0.6,49),color=C["Hybrid"],alpha=.85)
    ax.axvline(0,color="k",lw=.8,ls="--")
    ax.set_title(f"{a} − {b}  (mean {diff.mean():+.3f})",fontsize=8);ax.set_xlabel("Per-job ΔnDCG@5")
axs[0].set_ylabel("Jobs")
plt.tight_layout();plt.savefig(OUT+"per_job_diff.pdf");plt.close()
print("ok")
