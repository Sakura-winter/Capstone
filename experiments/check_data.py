import pandas as pd

data = pd.read_csv("data/benchmark.csv")

print("Dataset shape:", data.shape)
print("\nFirst five rows:")
print(data.head())

print("\nLabel Counts:")
print(data["relevance_label"].value_counts())

assert data["resume_text"].notna().all()
assert data["job_text"].notna().all()
assert set(data["relevance_label"].unique()).issubset({0,1,2})

print("\nData validation passed successfully.\n")
