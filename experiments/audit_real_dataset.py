
import pandas as pd

df = pd.read_csv("data/real_resume_job_pairs.csv")

print("\n========== DATASET OVERVIEW ==========")
print("Shape:", df.shape)

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum().sort_values(ascending=False).head(15))

print("\n========== DUPLICATE PAIRS ==========")
print(
    df.duplicated(
        subset=["resume_id", "job_id"]
    ).sum()
)

print("\n========== UNIQUE COUNTS ==========")
print("Unique resumes:", df["resume_id"].nunique())
print("Unique jobs:", df["job_id"].nunique())

print("\n========== FIT DISTRIBUTION ==========")
print(df["fit"].value_counts())

print("\n========== JOB DOMAIN DISTRIBUTION ==========")
print(df["job_domain"].value_counts())

print("\n========== PAIR TYPE DISTRIBUTION ==========")
print(df["pair_type"].value_counts())

print("\n========== RESUME LENGTH ==========")
print(df["resume_text_clean"].astype(str).str.len().describe())

print("\n========== JOB DESCRIPTION LENGTH ==========")
print(df["job_description"].astype(str).str.len().describe())

print("\n========== SAME DOMAIN VS DIFFERENT DOMAIN ==========")
print(
    pd.crosstab(
        df["pair_type"],
        df["fit"]
    )
)

print("\n========== MODEL DISTRIBUTION ==========")
print(df["model"].value_counts(dropna=False))

print("\nAudit completed.")
