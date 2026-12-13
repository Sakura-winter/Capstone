
import pandas as pd

df = pd.read_csv(
    "data/real_resume_job_pairs.csv",
    dtype={"job_id": "string", "resume_id": "string"},
    low_memory=False
)

print("Rows:", len(df))
print("Missing job IDs:", df["job_id"].isna().sum())
print("Unique job IDs:", df["job_id"].nunique())
print("Unique job descriptions:", df["job_description"].nunique())

# How many job descriptions map to multiple job IDs?
mapping = (
    df.groupby("job_description")["job_id"]
    .nunique()
)

print("\nDescriptions associated with multiple job IDs:")
print((mapping > 1).sum())

print("\nNumber of IDs per description:")
print(mapping.value_counts().sort_index())

# Check duplicate pair IDs
print("\nDuplicate pair IDs:",
      df["pair_id"].duplicated().sum())

print("\nMissing resume IDs:", df["resume_id"].isna().sum())

print("\nAudit completed.")
