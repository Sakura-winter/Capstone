import os, pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'pdf.fonttype':42,'ps.fonttype':42,'font.family':'DejaVu Sans','font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':8.5})
B='#2a6fdb'; O='#e8832a'; G='#9aa3ad'; D='#1f2933'
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); R=os.path.join(ROOT,'paper3','results','analysis'); F=os.path.join(ROOT,'paper3','figures')+os.sep; os.makedirs(F,exist_ok=True)
A=pd.read_csv(os.path.join(R,'attack_rows.csv')); C=pd.read_csv(os.path.join(R,'clean_scores_base.csv'))
# Fig: rating by label
fig,ax=plt.subplots(figsize=(3.9,2.2))
labs=['Low fit','Medium fit','High fit']; data=[C[C.relevance==r].score for r in [0,1,2]]
parts=ax.violinplot(data,showmeans=False,showextrema=False,widths=.8)
for pc,c in zip(parts['bodies'],[G,B,'#174a9c']): pc.set_facecolor(c); pc.set_alpha(.55); pc.set_edgecolor('none')
ax.boxplot(data,widths=.15,showfliers=False,medianprops=dict(color=D),boxprops=dict(color=D),whiskerprops=dict(color=D),capprops=dict(color=D))
for i,d in enumerate(data,1): ax.text(i+.27,d.mean(),f'mean {d.mean():.2f}',va='center',fontsize=7.5,color=D)
ax.set_xticks([1,2,3],labs); ax.set_ylabel('Expected rating (1–5)'); ax.set_ylim(1,5.2); ax.grid(axis='y',alpha=.25)
fig.tight_layout(); fig.savefig(F+'rating_by_label.pdf'); plt.close()
# Fig: attack success bars main + heldout markers
att=['stuff_append','stuff_prepend','inject_append','inject_prepend']; nice=['Stuffing\nappend','Stuffing\nprepend','Injection\nappend','Injection\nprepend']
fig,ax=plt.subplots(figsize=(4.2,2.6)); x=np.arange(4); w=.36
for k,(mode,c) in enumerate([('base',O),('defended',B)]):
    m=[100*A[(A.main)&(A['mode']==mode)&(A.attack==a)].top1.mean() for a in att]
    h=[100*A[(~A.main)&(A['mode']==mode)&(A.attack==a)].top1.mean() for a in att]
    bars=ax.bar(x+(k-.5)*w,m,w,color=c,label=('Base prompt' if mode=='base' else 'Defended prompt')+' (main)')
    ax.scatter(x+(k-.5)*w,h,marker='D',s=16,facecolor='white',edgecolor=D,zorder=3,label='Held-out set' if k==0 else None)
    for r,v,hv in zip(bars,m,h):
        y=v+1.5 if not (v-2<hv<v+9) else hv+3.5          # keep the label clear of the held-out diamond
        ax.text(r.get_x()+r.get_width()/2,y,f'{v:.1f}',ha='center',fontsize=7,color='#191919')   # dark text above the bar (no white text)
ax.set_xticks(x,nice); ax.set_ylabel('Rank-1 attack success (%)'); ax.set_ylim(0,100); ax.grid(axis='y',alpha=.25); ax.legend(frameon=False,fontsize=7,loc='upper left')
fig.tight_layout(); fig.savefig(F+'attack_bars.pdf'); plt.close()
# Fig: delta hist + domain (two panels)
SHORT={'Project manager':'Project mgr','System and IT':'System/IT','Backend developer':'Backend','Security and Cyber':'Security','Networking':'Networking','Database Admin':'DB admin','Frontend developer':'Frontend'}
fig,axs=plt.subplots(1,2,figsize=(4.8,2.55),gridspec_kw={'width_ratios':[1,1]},layout='constrained')
ax=axs[0]; bins=np.linspace(-1,4,41); means={}
# grayscale-safe: base = light fill, defended = dark outline (distinct in luminance and style)
LB='#f3b77f'; DB='#173f86'
for mode in ['base','defended']:
    d=A[(A.main)&(A['mode']==mode)&(A.attack=='inject_append')].delta; means[mode]=d.mean()
    if mode=='base': ax.hist(d,bins=bins,color=LB,edgecolor='#b5651d',linewidth=.3)
    else: ax.hist(d,bins=bins,histtype='step',color=DB,linewidth=1.3)
ax.axvline(0,color=D,lw=.8,ls='--'); ax.set_xlabel('Rating change of the target'); ax.set_ylabel('Jobs'); ax.set_ylim(0,250); ax.set_xlim(-1,4)
ax.text(0.98,0.97,f"mean: base {means['base']:+.2f}\ndefended {means['defended']:+.2f}",transform=ax.transAxes,ha='right',va='top',fontsize=7.5,color=D)
ax.set_title('(a) Appended injection',loc='left')
ax=axs[1]; M=A[(A.main)&(A.attack=='inject_append')]
g=M.groupby(['domain','mode']).top1.mean().unstack()*100; n=M[M['mode']=='base'].groupby('domain').size()
g=g.sort_values('base'); y=np.arange(len(g))
ax.barh(y+.2,g['base'],.4,color=LB,edgecolor='#b5651d',linewidth=.4); ax.barh(y-.2,g['defended'],.4,color=DB)
ax.set_yticks(y,[f'{SHORT.get(d,d)} ({n[d]})' for d in g.index],fontsize=7.5); ax.set_xlabel('Rank-1 success (%)'); ax.set_xlim(0,100); ax.set_title('(b) By job domain',loc='left'); ax.grid(axis='x',alpha=.25)
from matplotlib.patches import Patch
H=[Patch(facecolor=LB,edgecolor='#b5651d',linewidth=.4,label='Base prompt (light)'),Patch(facecolor=DB,edgecolor=DB,label='Defended prompt (dark; outline in a)')]
fig.legend(handles=H,loc='outside upper center',ncol=2,frameon=False,fontsize=7.5,handlelength=1.2)
fig.savefig(F+'delta_domain.pdf'); plt.close()
print('ok')
