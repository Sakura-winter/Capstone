# Builds the study table, evidence matrix, year figure and summary statistics from included.py + appraisal.py.
import re, json, collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('included.py').read()); exec(open('appraisal.py').read())
bib = open('../references.bib').read()
year = {k: int(y) for k, y in re.findall(r'@\w+\{(\w+),.*?\n\s*year\s*=\s*\{(\d{4})\}', bib, re.S)}
FIRST = {'aminou2026detecting':2026,'lievens2024effects':2024,'canagasuriam2024chatgpt':2024,'lukacik2024design':2024,'holtrop2025validity':2025,'suen2023revealing':2023,'junicic2024multimodal':2024}
fy = lambda k: FIRST.get(k, year[k])  # year of first (online) availability, used for growth statistics
CATS = ['Instruction injection', 'Lexical gaming', 'AI-assisted authoring', 'Fabrication \\& identity',
        'Assessment-channel manipulation', 'Formal models']
LABEL = {'Instruction injection': 'Instruction injection', 'Lexical gaming': 'Lexical gaming and ATS adaptation',
         'AI-assisted authoring': 'AI-assisted authoring and signal dilution',
         'Fabrication \\& identity': 'Fabrication, poisoning and identity fraud',
         'Assessment-channel manipulation': 'Assessment-channel manipulation',
         'Formal models': 'Formal and mechanism-design models (cross-cutting lens)'}
def q(k, status):
    e, r, n = Q[k]; return int(status == 'P') + e + r + n + int(k not in COI)
rows = sorted(S, key=lambda s: (CATS.index(s[1]), s[0]))
for s in S: assert s[0] in year, s[0]
qs = {s[0]: q(s[0], s[2]) for s in S}
json.dump(qs, open('qscore.json', 'w'), indent=0)
# study table
L = [r'\begin{small}', r'\begin{longtable}{>{\raggedright\arraybackslash}p{2.6cm}cc>{\raggedright\arraybackslash}p{2.3cm}>{\raggedright\arraybackslash}p{2.5cm}>{\raggedright\arraybackslash}p{5.2cm}}',
     r'\caption{Included studies ($n=%d$). Status: P = peer-reviewed, PP = preprint or working paper, G = grey literature (technical report, thesis, repository item, conference abstract). Q = evidence-profile score (0--5, \cref{sec:appraisal}). Findings are paraphrased from the studies.}\label{tab:studies}\\' % len(S),
     r'\toprule', r'Study & Status & Q & Target & Design & Main finding\\', r'\midrule', r'\endfirsthead',
     r'\toprule', r'Study & Status & Q & Target & Design & Main finding\\', r'\midrule', r'\endhead', r'\bottomrule', r'\endfoot']
cur = None
for k, c, st, tg, de, fi in rows:
    if c != cur: L.append(r'\multicolumn{6}{l}{\textit{%s}}\\' % LABEL[c]); cur = c
    L.append(r'\citet{%s} & %s & %d & %s & %s & %s\\' % (k, st, qs[k], tg, de, fi))
L += [r'\end{longtable}', r'\end{small}']
open('../sections/table_studies.tex', 'w').write('\n'.join(L) + '\n')
# matrix
cols = list(TARGET)
SHORT = {'Keyword / sparse':'Keyword / sparse','Embedding / learned matcher':'Embedding / learned','LLM screener':'LLM screener','Human evaluator':'Human evaluator','AI-assessed interview / test':'AI-scored interview / test','Verification / identity':'Verification / identity'}
cat = {s[0]: s[1] for s in S}
M = {c: {t: sum(1 for k in TARGET[t] if cat[k] == c) for t in cols} for c in CATS}
tot = {t: len(set(TARGET[t])) for t in cols}
unplaced = [s[0] for s in S if not any(s[0] in TARGET[t] for t in cols)]
T = [r'\begin{table}[t]', r'\centering',
     r'\caption{Evidence matrix: number of included studies by manipulation category (rows) and type of screening system studied (columns). A study can appear in more than one column. %s studies that address no specific screening system (formal models, commentaries, policy frameworks and a stand-alone authorship detector) are not placed. Dashes mark gaps.}' % {8:'Eight',7:'Seven',9:'Nine',10:'Ten'}.get(len(unplaced),str(len(unplaced))),
     r'\label{tab:matrix}', r'\small', r'\begin{tabular}{l' + 'c' * len(cols) + '}', r'\toprule',
     ' & ' + ' & '.join(r'\rotatebox{90}{%s}' % SHORT[t] for t in cols) + r'\\', r'\midrule']
for c in CATS:
    T.append(LABEL[c].split(' (')[0] + ' & ' + ' & '.join(str(M[c][t]) if M[c][t] else '--' for t in cols) + r'\\')
T += [r'\midrule', 'Studies per system type & ' + ' & '.join(str(tot[t]) for t in cols) + r'\\', r'\bottomrule', r'\end{tabular}', r'\end{table}']
open('../sections/table_matrix.tex', 'w').write('\n'.join(T) + '\n')
# year figure (colour-blind-safe Okabe-Ito palette)
pal = ['#0072B2', '#E69F00', '#009E73', '#CC79A7', '#56B4E9', '#D55E00']
yrs = list(range(min(fy(s[0]) for s in S), max(fy(s[0]) for s in S) + 1))
fig, ax = plt.subplots(figsize=(7, 3.2)); bottom = [0] * len(yrs)
for c, col in zip(CATS, pal):
    v = [sum(1 for s in S if s[1] == c and fy(s[0]) == y) for y in yrs]
    ax.bar(yrs, v, bottom=bottom, color=col, label=LABEL[c].replace('\\&', '&').split(' (')[0], edgecolor='white', linewidth=0.5)
    bottom = [a + b for a, b in zip(bottom, v)]
ax.set_xticks(yrs); ax.set_xticklabels([str(y) for y in yrs], rotation=45, fontsize=8); ax.set_ylabel('Studies')
ax.legend(fontsize=7, frameon=False, loc='upper left'); ax.spines[['top', 'right']].set_visible(False)
plt.tight_layout(); plt.savefig('../figures/years.pdf'); plt.close()
stats = dict(n=len(S), by_cat=collections.Counter(LABEL[s[1]] for s in S), by_status=collections.Counter(s[2] for s in S),
             recent=sum(1 for s in S if fy(s[0]) >= 2025), years=(min(yrs), max(yrs)),
             q_median=sorted(qs.values())[len(qs) // 2], q_range=(min(qs.values()), max(qs.values())),
             q5=[k for k, v in qs.items() if v == 5], q_by_cat={LABEL[c]: sorted(qs[s[0]] for s in S if s[1] == c) for c in CATS},
             matrix=M, per_type=tot, unplaced=unplaced, coi=sorted(COI))
json.dump(stats, open('review_stats.json', 'w'), indent=1); print(json.dumps(stats, indent=1))
