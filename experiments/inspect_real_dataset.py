
from datasets import load_dataset

print("Loading resume-job matching dataset...")

dataset = load_dataset(
    "anatiagent/resume-posting-pairs",
    "main",
    split="train"
)

print("\nDataset size:", len(dataset))
print("\nColumns:")
print(dataset.column_names)

print("\nFirst example:")

sample = dataset[0]

for key, value in sample.items():
    print(f"\n{key}:")
    print(str(value)[:500])

print("\nFit distribution:")
print(dataset.to_pandas()["fit"].value_counts())

print("\nJob domains:")
print(dataset.to_pandas()["job_domain"].value_counts())

# Save a local copy
df = dataset.to_pandas()

df.to_csv(
    "data/real_resume_job_pairs.csv",
    index=False
)

print("\nSaved to data/real_resume_job_pairs.csv")
