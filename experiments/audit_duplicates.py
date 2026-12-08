
import pandas as pd

df = pd.read_csv(
    "data/real_resume_job_pairs.csv",
    dtype={"job_id": str, "resume_id": str},
    low_memory=False
)

# Normalize text for duplicate detection
df["resume_hash_text"] = (
    df["resume_text_clean"]
    .fillna("")
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

df["job_hash_text"] = (
    df["job_description"]
    .fillna("")
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

print("Duplicate resume contents:",
      df["resume_hash_text"].duplicated().sum())

print("Unique resume contents:",
      df["resume_hash_text"].nunique())

print("Duplicate job descriptions:",
      df["job_hash_text"].duplicated().sum())

print("Unique job descriptions:",
      df["job_hash_text"].nunique())

print("\nPairs per job:")
print(df.groupby("job_id").size().describe())

print("\nFit distribution per job:")
print(
    df.groupby("job_id")["fit"]
    .nunique()
    .value_counts()
    .sort_index()
)

print("\nFit distribution by pair type:")
print(pd.crosstab(df["pair_type"], df["fit"]))

print("\nJob domain versus resume domain:")
print(pd.crosstab(df["job_domain"], df["resume_domain"]))

print("\nAudit completed.")
