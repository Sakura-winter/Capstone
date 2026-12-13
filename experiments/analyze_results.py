
# ==============================================================
# SECOND-STAGE RESEARCH ANALYSIS
# Resume-Job Matching Experiments
#
# Uses existing experiment outputs.
# Does NOT reload or rerun embedding models.
#
# Outputs:
# 1. Domain-wise performance
# 2. Ranking errors
# 3. Hybrid improvement analysis
# 4. Score distributions
# 5. Bootstrap confidence intervals
# 6. Dataset composition
# 7. Research charts
# ==============================================================

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import ndcg_score

warnings.filterwarnings("ignore")

# ================= CONFIGURATION =================

INPUT = "results/all_matching_scores.csv"
OUTPUT = "results/second_stage"

TOP_K = 5
BOOTSTRAP_ITERATIONS = 5000
RANDOM_SEED = 42

os.makedirs(OUTPUT, exist_ok=True)

np.random.seed(RANDOM_SEED)

print("=" * 65)
print("SECOND-STAGE RESEARCH ANALYSIS")
print("=" * 65)

# ================= LOAD DATA =================

print("\n[1] Loading experiment results...")

df = pd.read_csv(
    INPUT,
    dtype={"job_id": str, "resume_id": str},
    low_memory=False
)

required = [
    "job_id",
    "resume_id",
    "fit",
    "relevance",
    "tfidf_score",
    "minilm_score",
    "gemma_score",
    "hybrid_score"
]

missing = set(required) - set(df.columns)

if missing:
    raise ValueError(f"Missing columns: {missing}")

df["fit"] = df["fit"].astype(str).str.lower()

METHODS = {
    "TF-IDF": "tfidf_score",
    "MiniLM": "minilm_score",
    "EmbeddingGemma": "gemma_score",
    "Hybrid": "hybrid_score"
}

print("Rows:", len(df))
print("Jobs:", df["job_id"].nunique())
print("Resumes:", df["resume_id"].nunique())

# ================= PREPARE JOB GROUPS =================

print("\n[2] Preparing ranking groups...")

job_groups = {}

for job_id, group in df.groupby("job_id", sort=False):

    if (
        len(group) >= 2
        and group["relevance"].nunique() >= 2
    ):
        job_groups[job_id] = group.copy()

print("Eligible jobs:", len(job_groups))

# ================= EVALUATION FUNCTION =================

def calculate_ndcg(group, score_column):

    actual = group["relevance"].to_numpy()
    predicted = group[score_column].to_numpy()

    return float(
        ndcg_score(
            actual.reshape(1, -1),
            predicted.reshape(1, -1),
            k=TOP_K
        )
    )


def calculate_mrr(group, score_column):

    order = np.argsort(
        -group[score_column].to_numpy(),
        kind="stable"
    )

    relevance = group["relevance"].to_numpy()[order]

    positions = np.where(relevance > 0)[0]

    if len(positions) == 0:
        return 0.0

    return 1.0 / (positions[0] + 1)


def calculate_precision(group, score_column):

    order = np.argsort(
        -group[score_column].to_numpy(),
        kind="stable"
    )

    relevance = group["relevance"].to_numpy()[order]

    return float(
        np.mean(relevance[:TOP_K] > 0)
    )


# ================= DOMAIN-WISE ANALYSIS =================

print("\n[3] Domain-wise performance...")

if "job_domain" not in df.columns:
    print("job_domain unavailable. Skipping domain analysis.")

    domain_results = pd.DataFrame()

else:

    domain_records = []

    for job_id, group in job_groups.items():

        domain = group["job_domain"].iloc[0]

        for method, score_column in METHODS.items():

            domain_records.append({
                "job_id": job_id,
                "job_domain": domain,
                "method": method,
                "nDCG@5": calculate_ndcg(group, score_column),
                "MRR": calculate_mrr(group, score_column),
                "Precision@5": calculate_precision(
                    group, score_column
                )
            })

    domain_df = pd.DataFrame(domain_records)

    domain_results = (
        domain_df
        .groupby(["job_domain", "method"])
        .agg(
            nDCG_at_5=("nDCG@5", "mean"),
            MRR=("MRR", "mean"),
            Precision_at_5=("Precision@5", "mean"),
            evaluated_jobs=("job_id", "nunique")
        )
        .reset_index()
    )

    domain_results.to_csv(
        f"{OUTPUT}/domain_wise_performance.csv",
        index=False
    )

    print(domain_results.to_string(index=False))


# ================= JOB-LEVEL PERFORMANCE =================

print("\n[4] Calculating per-job performance...")

job_records = []

for job_id, group in job_groups.items():

    record = {
        "job_id": job_id,
        "job_domain": (
            group["job_domain"].iloc[0]
            if "job_domain" in group.columns
            else "Unknown"
        ),
        "candidate_count": len(group)
    }

    for method, score_column in METHODS.items():

        record[f"{method}_nDCG"] = calculate_ndcg(
            group, score_column
        )

    job_records.append(record)

job_performance = pd.DataFrame(job_records)

job_performance.to_csv(
    f"{OUTPUT}/per_job_performance.csv",
    index=False
)


# ================= RANKING ERROR ANALYSIS =================

print("\n[5] Identifying ranking errors...")

error_records = []

for job_id, group in job_groups.items():

    ranked = group.sort_values(
        "tfidf_score",
        ascending=False
    ).copy()

    ranked["tfidf_rank"] = np.arange(1, len(ranked) + 1)

    high_relevance = ranked[
        ranked["relevance"] == 2
    ]

    for _, row in high_relevance.iterrows():

        error_records.append({
            "job_id": job_id,
            "job_domain": (
                row["job_domain"]
                if "job_domain" in row.index
                else "Unknown"
            ),
            "resume_id": row["resume_id"],
            "relevance": row["relevance"],
            "tfidf_rank": row["tfidf_rank"],
            "tfidf_score": row["tfidf_score"],
            "minilm_score": row["minilm_score"],
            "gemma_score": row["gemma_score"],
            "hybrid_score": row["hybrid_score"],
            "missed_top_5": row["tfidf_rank"] > 5
        })

ranking_errors = pd.DataFrame(error_records)

ranking_errors.to_csv(
    f"{OUTPUT}/high_relevance_ranking_analysis.csv",
    index=False
)

print(
    "High-relevance candidates:",
    len(ranking_errors)
)

print(
    "High-relevance candidates outside TF-IDF top 5:",
    ranking_errors["missed_top_5"].sum()
)


# ================= HYBRID IMPROVEMENT ANALYSIS =================

print("\n[6] Hybrid improvement analysis...")

job_performance["hybrid_gain"] = (
    job_performance["Hybrid_nDCG"]
    - job_performance["EmbeddingGemma_nDCG"]
)

job_performance["hybrid_vs_tfidf"] = (
    job_performance["Hybrid_nDCG"]
    - job_performance["TF-IDF_nDCG"]
)

print(
    "Jobs where hybrid beats Gemma:",
    (job_performance["hybrid_gain"] > 0).sum()
)

print(
    "Jobs where hybrid beats TF-IDF:",
    (job_performance["hybrid_vs_tfidf"] > 0).sum()
)

print(
    "Average hybrid improvement over Gemma:",
    job_performance["hybrid_gain"].mean()
)

print(
    "Average hybrid improvement over TF-IDF:",
    job_performance["hybrid_vs_tfidf"].mean()
)

job_performance.to_csv(
    f"{OUTPUT}/per_job_performance.csv",
    index=False
)


# ================= SCORE DISTRIBUTION =================

print("\n[7] Score distribution analysis...")

distribution_records = []

for method, score_column in METHODS.items():

    for relevance, group in df.groupby("relevance"):

        distribution_records.append({
            "method": method,
            "relevance": relevance,
            "count": len(group),
            "mean_score": group[score_column].mean(),
            "median_score": group[score_column].median(),
            "std_score": group[score_column].std()
        })

score_distribution = pd.DataFrame(
    distribution_records
)

score_distribution.to_csv(
    f"{OUTPUT}/score_distributions.csv",
    index=False
)

print(score_distribution.to_string(index=False))


# ================= BOOTSTRAP SIGNIFICANCE =================

print("\n[8] Paired bootstrap significance analysis...")

metric_columns = {
    method: f"{method}_nDCG"
    for method in METHODS
}

comparisons = [
    ("TF-IDF", "MiniLM"),
    ("TF-IDF", "EmbeddingGemma"),
    ("TF-IDF", "Hybrid"),
    ("Hybrid", "EmbeddingGemma"),
    ("EmbeddingGemma", "MiniLM")
]

bootstrap_results = []

for method_a, method_b in comparisons:

    a = job_performance[
        metric_columns[method_a]
    ].to_numpy()

    b = job_performance[
        metric_columns[method_b]
    ].to_numpy()

    differences = a - b

    observed_difference = differences.mean()

    samples = np.empty(BOOTSTRAP_ITERATIONS)

    for i in range(BOOTSTRAP_ITERATIONS):

        indices = np.random.randint(
            0, len(differences), len(differences)
        )

        samples[i] = differences[indices].mean()

    lower, upper = np.percentile(
        samples, [2.5, 97.5]
    )

    bootstrap_results.append({
        "comparison": f"{method_a} vs {method_b}",
        "mean_difference": observed_difference,
        "CI_lower_95": lower,
        "CI_upper_95": upper,
        "significant_by_bootstrap_CI": (
            lower > 0 or upper < 0
        )
    })

bootstrap_df = pd.DataFrame(bootstrap_results)

bootstrap_df.to_csv(
    f"{OUTPUT}/bootstrap_significance.csv",
    index=False
)

print(bootstrap_df.to_string(index=False))


# ================= DATASET COMPOSITION =================

print("\n[9] Dataset composition analysis...")

composition = {
    "total_rows": len(df),
    "unique_jobs": df["job_id"].nunique(),
    "unique_resumes": df["resume_id"].nunique(),
    "eligible_jobs": len(job_groups),
    "high_relevance": int((df["relevance"] == 2).sum()),
    "medium_relevance": int((df["relevance"] == 1).sum()),
    "low_relevance": int((df["relevance"] == 0).sum())
}

if "pair_type" in df.columns:
    composition["pair_type_distribution"] = (
        df["pair_type"].value_counts().to_dict()
    )

if "job_domain" in df.columns:
    composition["job_domain_distribution"] = (
        df["job_domain"].value_counts().to_dict()
    )

with open(
    f"{OUTPUT}/dataset_composition.json",
    "w"
) as f:
    import json
    json.dump(composition, f, indent=4)

print(composition)


# ================= CHARTS =================

print("\n[10] Generating charts...")

if not domain_results.empty:

    pivot = domain_results.pivot(
        index="job_domain",
        columns="method",
        values="nDCG_at_5"
    )

    ax = pivot.plot(
        kind="bar",
        figsize=(13, 7),
        width=0.8
    )

    ax.set_title("Domain-wise nDCG@5")
    ax.set_ylabel("nDCG@5")
    ax.set_xlabel("Job domain")
    ax.set_ylim(0, 1)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT}/domain_wise_ndcg.png",
        dpi=200
    )

    plt.close()


# Overall method comparison

overall = pd.DataFrame([
    {
        "method": method,
        "nDCG@5": job_performance[
            f"{method}_nDCG"
        ].mean()
    }
    for method in METHODS
])

ax = overall.plot(
    x="method",
    y="nDCG@5",
    kind="bar",
    legend=False,
    figsize=(9, 5)
)

ax.set_ylim(0, 1)
ax.set_title("Overall Ranking Performance")
ax.set_ylabel("Mean nDCG@5")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(
    f"{OUTPUT}/overall_ndcg.png",
    dpi=200
)

plt.close()


# Hybrid improvement distribution

plt.figure(figsize=(9, 5))

plt.hist(
    job_performance["hybrid_gain"],
    bins=40
)

plt.axvline(0, linestyle="--")

plt.title("Hybrid Improvement over EmbeddingGemma")
plt.xlabel("Per-job nDCG difference")
plt.ylabel("Number of jobs")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT}/hybrid_improvement.png",
    dpi=200
)

plt.close()


# ================= FINAL SUMMARY =================

print("\n" + "=" * 65)
print("SECOND-STAGE ANALYSIS COMPLETED")
print("=" * 65)

print("\nGenerated files:")

for filename in sorted(os.listdir(OUTPUT)):
    print("-", filename)

print("\nOutput folder:")
print(os.path.abspath(OUTPUT))

print("\nIMPORTANT:")
print("Bootstrap intervals quantify sampling uncertainty")
print("across the evaluated job groups.")
print("They do not account for uncertainty in LLM-generated labels.")

