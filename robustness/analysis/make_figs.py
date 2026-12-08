import glob, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.size':8.5,'axes.edgecolor':'#666666','axes.labelcolor':'#191919','xtick.color':'#666666','ytick.color':'#666666',
 'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
C=['#257de0','#f47230','#00b894','#f2a600']; import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'results/analysis/figures/'); os.makedirs(OUT,exist_ok=True); RES=os.path.join(ROOT,'results/scores/')

# F1 overview diagram
fig,ax=plt.subplots(figsize=(6.6,2.3)); ax.set_xlim(0,100); ax.set_ylim(0,34); ax.axis('off')
def box(x,y,w,h,t,fc='#eef4fd',ec='#257de0'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',fc=fc,ec=ec,lw=1)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=7.6)
def arr(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='->',lw=0.9,color='#666666'))
box(1,19,17,12,'Job posting +\ncandidate resumes\n(LLM fit labels)')
box(1,2,17,12,'Stuffing attack on the\nworst low-fit resume\n(append / prepend /\ninside / unseen)',fc='#fef1ea',ec='#f47230')
box(27,10.5,22,13,'Scorers\nTF-IDF, BM25, coverage\nzero-shot e5\nfine-tuned e5 (std/robust)\n+ coverage fusion')
box(58,19,18,12,'Clean ranking\nnDCG@5, MRR, P@5\n(5-fold CV, 3 seeds)')
box(58,2,18,12,'Attacked ranking\nrank-1 / top-3\nattack success',fc='#fef1ea',ec='#f47230')
box(84,10.5,15,13,'Accuracy–\nrobustness\nfrontier +\ndefences',fc='#e6f8f4',ec='#00b894')
arr(18.5,25,26.5,19.5); arr(18.5,8,26.5,14.5); arr(49.5,19.5,57.5,24.5); arr(49.5,14.5,57.5,8.5); arr(76.5,25,83.5,20); arr(76.5,8,83.5,14)
fig.tight_layout(pad=0.1); fig.savefig(OUT+'overview.pdf'); fig.savefig(OUT+'overview.png',dpi=140)

# F2 score compression
d=pd.concat([pd.read_csv(f,dtype={'job_id':str}) for f in glob.glob(RES+'scores_test_f*.csv')])
d['ft']=d.filter(like='standard_s1').bfill(axis=1).iloc[:,0]
fig,axs=plt.subplots(1,2,figsize=(6.6,2.3))
for ax,(col,ttl) in zip(axs,[('e5-base-v2_zeroshot','Zero-shot e5'),('ft','Fine-tuned e5 (FT-standard, seed 1)')]):
    lo,hi=d[col].quantile([.005,.995]); bins=np.linspace(lo,hi,45)
    for r,lab,c in [(0,'low fit',C[1]),(1,'medium fit',C[3]),(2,'high fit',C[0])]:
        ax.hist(d[d.relevance==r][col],bins=bins,histtype='step',lw=1.6,color=c,label=lab,density=True)
    ax.set_title(ttl,fontsize=8.5,color='#191919'); ax.set_xlabel('cosine similarity (job, resume)'); ax.set_yticks([])
axs[0].set_ylabel('density'); axs[1].legend(frameon=False,fontsize=7.5,loc='upper left')
fig.tight_layout(); fig.savefig(OUT+'score_compression.pdf'); fig.savefig(OUT+'score_compression.png',dpi=140)

# F3 truncation artefact: rank-1 by position
p=pd.read_csv(os.path.join(ROOT,'results/analysis/pooled_main_seedagg.csv'),header=[0,1],index_col=0)
fams=[('e5-base-v2_zeroshot','e5 zero-shot'),('FT-standard','FT-standard'),('FT-robust','FT-robust'),('FT-robust_inside','FT-robust-inside')]
pos=[('top1_append','append (end)'),('top1_prepend','prepend (start)'),('top1_inside','inside (first 200 words)')]
fig,ax=plt.subplots(figsize=(6.0,2.5)); x=np.arange(len(fams)); w=0.26
for k,(c,lab) in enumerate(pos):
    v=[100*p.loc[f,(c,'mean')] for f,_ in fams]; b=ax.bar(x+(k-1)*w,v,w-0.02,color=C[k],label=lab)
    for xi,vi in zip(x+(k-1)*w,v): ax.text(xi,vi+1.2,f'{vi:.0f}' if vi>=1 else f'{vi:.1f}',ha='center',fontsize=7,color='#191919')
ax.set_xticks(x,[l for _,l in fams]); ax.set_ylabel('attack success (%)\nworst candidate ranked first'); ax.set_ylim(0,88)
ax.legend(frameon=False,fontsize=7.5,title='payload position',title_fontsize=7.5); ax.grid(axis='y',alpha=.25)
fig.tight_layout(); fig.savefig(OUT+'truncation.pdf'); fig.savefig(OUT+'truncation.png',dpi=140)

# F4 unseen heatmap
u=pd.read_csv(os.path.join(ROOT,'results/analysis/unseen_attacks.csv')); u=u[(u.set=='main')&(u.k==1)]
order=['TF-IDF','BM25','Coverage','TF-IDF+Coverage','e5 zero-shot','FT-standard','FT-robust','FT-robust_inside','FT-standard+Coverage','FT-robust+Coverage','FT-robust_inside+Coverage']
atk=['trained recipe (prepend)','once10','top20','skills','sentence']
M=u.pivot(index='method',columns='attack',values='rate').reindex(order)[atk]
from matplotlib.colors import LinearSegmentedColormap
cm=LinearSegmentedColormap.from_list('b',['#ffffff','#cce3fd','#84b9f3','#257de0','#0f4a96'])
fig,ax=plt.subplots(figsize=(5.2,3.4)); im=ax.imshow(M.values,cmap=cm,vmin=0,vmax=100,aspect='auto')
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        v=M.values[i,j]; ax.text(j,i,f'{v:.0f}' if v>=1 else f'{v:.1f}',ha='center',va='center',fontsize=7.2,color='white' if v>55 else '#191919')
ax.set_xticks(range(len(atk)),['training\nrecipe','once10','top20','skills','sentence']); ax.set_yticks(range(len(order)),[o.replace('_inside','-inside').replace('+',' + ') for o in order])
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
ax.axvline(0.5,color='#666666',lw=0.8); ax.text(2.5,-0.95,'unseen attacks',ha='center',fontsize=7.5,color='#666666')
cb=fig.colorbar(im,ax=ax,fraction=0.04,pad=0.02); cb.set_label('attack success (%)'); cb.outline.set_visible(False)
fig.tight_layout(); fig.savefig(OUT+'unseen_heatmap.pdf'); fig.savefig(OUT+'unseen_heatmap.png',dpi=140)
print('ok')
