# Paper 2: Systematic review data

Data and scripts behind *Gaming the Algorithmic Gatekeeper: A Systematic Review of Applicant Manipulation and Defences in AI-Based Résumé Screening*.

| File | Contents |
|---|---|
| `review_data/search_protocol.json` | databases, search strings and dates |
| `review_data/fetch_all.py`, `get.py`, `arxiv.py` | database searches; raw records in `records.json`, `arxiv.json`, `s3.json` |
| `review_data/triage.py` | rule-based triage applied before title/abstract screening |
| `review_data/screened_titles_abstracts.csv`, `screened_268.csv`, `excl_reasons*.json` | title/abstract and full-text screening with exclusion reasons |
| `review_data/snowball.py`, `snowball.json`, `second_pass_*.json`, `expansion_stats.json` | backward/forward snowballing and the second search pass |
| `review_data/appraisal.py`, `qscore.json` | quality appraisal of the included studies (empirical evaluation, real data, sample size reported) |
| `review_data/included.py`, `included_studies_for_checking.csv` | included studies with category, status, target, design and finding |
| `review_data/build_tables.py`, `review_stats.json` | study table, evidence matrix, year figure and summary statistics |
| `review_data/NOTES_counts.md` | how the counts in the PRISMA flow were reconciled |
| `Paper2_reference_verification.csv` | check of every reference against Crossref / OpenAlex |
