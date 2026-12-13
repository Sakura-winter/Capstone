import os, sys, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
RES, DEF, OUT, FW = sys.argv[1:5]   # scores dir (GPU run), defences dir, output dir, fusion_weights.csv
src = open(os.path.join(HERE, 'analyze_aws.py')).read(); head = src[:src.index('rows, pj_all, att_all = [], {}, {}')]
sys.argv = ['x', RES, OUT]; exec(head)
ren = lambda c: re.sub(r"_f\d$", "", c)
ATTK = {}
for s in SETS:
    d, a = D[s]
    ds = pd.read_csv(f"{DEF}/defence_scores_{s}.csv", dtype={"job_id": str, "resume_id": str}).drop(columns=["relevance", "removed_frac"])
    d2 = d.merge(ds, on=["job_id", "resume_id"], how="left"); assert len(d2) == len(d) and d2["Coverage-ctx"].notna().all()
    D[s] = (d2, a)
    u = pd.read_csv(f"{RES}/attack_unseen_{s}.csv", dtype={"job_id": str, "resume_id": str}); u["method"] = u.method.map(ren)
    da = pd.read_csv(f"{DEF}/defence_attack_{s}.csv", dtype={"job_id": str, "resume_id": str})
    ATTK[s] = pd.concat([a, u, da[da.method != "removed_frac"]], ignore_index=True)
JOBS.clear(); JOBS.update({id(D[s][0]): dict(tuple(D[s][0].groupby("job_id"))) for s in SETS})

def rank(s, sc, pos, k=1):
    d = D[s][0]; at = ATTK[s][ATTK[s].position == pos]; J = JOBS[id(d)]; res = {}
    for (j, r), x in at.groupby(['job_id', 'resume_id']):
        g = J[j].copy(); i = g.index[g.resume_id == r][0]
        for _, row in x.iterrows():
            if row.method in g.columns: g.loc[i, row.method] = row.score
        sv = pd.Series(np.asarray(sc(g), float), index=g.index); res[j] = ((sv.drop(i) > sv[i]).sum() + 1) <= k
    return pd.Series(res, dtype=float)

W = pd.read_csv(FW)
fams = {
 'TF-IDF': [lambda s: single('TF-IDF')], 'TF-IDF (sanitised)': [lambda s: single('TF-IDF-san')],
 'BM25': [lambda s: single('BM25')], 'BM25 (sanitised)': [lambda s: single('BM25-san')],
 'Coverage': [lambda s: single('Coverage')], 'Coverage (sanitised)': [lambda s: single('Coverage-san')],
 'Coverage-ctx': [lambda s: single('Coverage-ctx')],
 'TF-IDF+Coverage': [lambda s: hyb('TF-IDF', 'Coverage', .5)],
 'TF-IDF+Coverage (sanitised)': [lambda s: hyb('TF-IDF-san', 'Coverage-san', .5)],
 'TF-IDF+Coverage-ctx': [lambda s: hyb('TF-IDF', 'Coverage-ctx', .5)],
 'TF-IDF+Coverage-ctx (sanitised)': [lambda s: hyb('TF-IDF-san', 'Coverage-ctx', .5)],
}
for v in ['standard', 'robust', 'robust_inside']:
    for cov in ['Coverage', 'Coverage-ctx']:
        fams[f'FT-{v}+{cov}'] = [(lambda s, c=f'e5-base-v2_{v}_s{k}', cv=cov, w=W[W.model == f'{v} s{k}'].set_index('set').w_dense: hyb(c, cv, w[s])) for k in (1, 2, 3)]
POSL = ['prepend', 'append', 'once10', 'top20', 'skills', 'sentence', 'spread']
rows = []; PJ = {}
for name, scs in fams.items():
    for setname, ss in [('main', SETS[:5]), ('heldout', ['heldout'])]:
        nd = pd.concat([pd.concat([perjob_ndcg(D[s][0], f(s)) for s in ss]) for f in scs], axis=1).mean(1)
        row = dict(method=name, set=setname, ndcg=nd.mean()); PJ[(name, setname, 'ndcg')] = nd
        for p in POSL:
            if p == 'spread' and name.startswith('FT-'): row[p] = np.nan; continue   # dense scores for 'spread' need the GPU run
            P = pd.concat([pd.concat([rank(s, f(s), p) for s in ss]) for f in scs], axis=1).mean(1)
            row[p] = 100 * P.mean(); PJ[(name, setname, p)] = P
        rows.append(row); print(name, setname, {k: round(v, 3) for k, v in row.items() if isinstance(v, float)}, flush=True)
T = pd.DataFrame(rows); T.to_csv(os.path.join(OUT, 'defences.csv'), index=False); pd.to_pickle(PJ, os.path.join(OUT, 'defences_perjob.pkl'))
