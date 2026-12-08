import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT,'code'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
pts=[('TF-IDF',.897,97.2,'L'),('BM25',.893,47.9,'L'),('Coverage',.841,35.9,'L'),('TF-IDF+Cov',.912,52.2,'L'),
('e5 zero-shot',.839,76.8,'Z'),('FT-standard',.896,16.9,'F'),('FT-robust',.885,5.4,'F'),('FT-robust-inside',.869,0.1,'F'),
('FT-standard+Cov',.911,12.0,'C'),('FT-robust+Cov',.904,5.2,'C'),('FT-robust-inside+Cov',.892,1.2,'C')]
sty={'L':('#7a7a7a','s','Lexical / skill'),'Z':('#c0504d','^','Zero-shot dense'),'F':('#2f6db5','o','Fine-tuned e5'),'C':('#2a9d6f','D','Fine-tuned e5 + Coverage')}
fig,ax=plt.subplots(figsize=(6.2,3.9)); seen=set()
off={'TF-IDF':(5,-10),'BM25':(5,4),'Coverage':(5,4),'TF-IDF+Cov':(5,4),'e5 zero-shot':(5,4),'FT-standard':(-8,8),'FT-robust':(5,-9),
'FT-robust-inside':(5,4),'FT-standard+Cov':(6,2),'FT-robust+Cov':(6,6),'FT-robust-inside+Cov':(6,-3)}
for n,x,y,k in pts:
    c,m,l=sty[k]; ax.scatter(y,x,c=c,marker=m,s=42,label=None if k in seen else l,zorder=3); seen.add(k)
    ax.annotate(n,(y,x),xytext=off[n],textcoords='offset points',fontsize=7.5)
ax.set_xlabel('Attack success: low-fit résumé ranked first, prepended stuffing (%)'); ax.set_ylabel('nDCG@5 (clean)')
ax.set_xlim(-4,108); ax.set_ylim(0.833,0.921); ax.grid(alpha=.3); ax.legend(fontsize=7.5,loc='center right'); ax.annotate('more robust',xy=(30,.857),xytext=(55,.857),fontsize=7,arrowprops=dict(arrowstyle='->',lw=.8),va='center')
fig.tight_layout(); fig.savefig(os.path.join(ROOT,'results/analysis/frontier.pdf')); fig.savefig(os.path.join(ROOT,'results/analysis/frontier.png'),dpi=150)
