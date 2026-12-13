
import pandas as pd
import re
from sentence_transformers import SentenceTransformer


# Required skills for each job.
REQUIRED_SKILLS = {
    "J1": ["Python", "SQL", "Flask", "REST APIs"],
    "J2": ["AWS", "Docker", "Linux"],
    "J3": ["SQL", "PostgreSQL"],
    "J4": ["Python", "pandas"],
}



import re


def skill_coverage_score(resume, required_skills):
    matched = []

    for skill in required_skills:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, resume, flags=re.IGNORECASE):
            matched.append(skill)

    if not required_skills:
        return 0.0

    return len(matched) / len(required_skills) * 100


required = ["SQL", "PostgreSQL"]

tests = [
    ("SQL and PostgreSQL", 100.0),
    ("PostgreSQL only", 50.0),
    ("NoSQL only", 0.0),
    ("SQL only", 50.0),
]

for resume, expected in tests:
    actual = skill_coverage_score(resume, required)
    print(
        f"{resume!r}: expected={expected:.1f}, actual={actual:.1f}"
    )
    assert actual == expected, f"Test failed for {resume!r}"

print("\nAll skill matching tests passed.")



def main():
    data = pd.read_csv("data/benchmark.csv")

    # Load the pretrained semantic model.
    print("Loading sentence embedding model...")
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    resume_embeddings = model.encode(
        data["resume_text"].tolist(),
        normalize_embeddings=True,
    )

    job_embeddings = model.encode(
        data["job_text"].tolist(),
        normalize_embeddings=True,
    )

    # Semantic similarity, scaled to a 0-100 range.
    data["semantic_score"] = [
        float(resume_embeddings[i] @ job_embeddings[i]) * 100
        for i in range(len(data))
    ]

    # Explicit skill coverage.
    data["skill_coverage_score"] = [
        skill_coverage_score(
            data.iloc[i]["resume_text"],
            REQUIRED_SKILLS[data.iloc[i]["job_id"]],
        )
        for i in range(len(data))
    ]

    # Initial hybrid: equal weight for semantics and skill coverage.
    alpha = 0.5

    data["hybrid_score"] = (
        alpha * data["semantic_score"]
        + (1 - alpha) * data["skill_coverage_score"]
    )

    print("\nHybrid matching results:")

    print(
        data[
            [
                "resume_id",
                "job_id",
                "relevance_label",
                "semantic_score",
                "skill_coverage_score",
                "hybrid_score",
            ]
        ].round(2).to_string(index=False)
    )

    # Evaluate ranking quality per job.
    from sklearn.metrics import ndcg_score

    print("\nRanking evaluation (nDCG@2 and nDCG@5):")

    for job_id, group in data.groupby("job_id"):
        labels = group["relevance_label"].to_numpy()

        for method in [
            "semantic_score",
            "skill_coverage_score",
            "hybrid_score",
        ]:
            scores = group[method].to_numpy()

            ndcg2 = ndcg_score([labels], [scores], k=2)
            ndcg5 = ndcg_score([labels], [scores], k=5)

            print(
                f"{job_id} | {method} | "
                f"nDCG@2: {ndcg2:.4f} | "
                f"nDCG@5: {ndcg5:.4f}"
            )

    data.to_csv("results/hybrid_scores.csv", index=False)
    print("\nSaved results to results/hybrid_scores.csv")


    # Inspect the top 3 candidates for each job
    print("\nTop 3 candidates per job:")

    for job_id, group in data.groupby("job_id"):
        print(f"\n{job_id}:")

        for method in [
            "semantic_score",
            "skill_coverage_score",
            "hybrid_score",
        ]:
            top = group.sort_values(
                method, ascending=False
            ).head(3)

            print(f"\n{method}:")
            print(
                top[
                    ["resume_id", "relevance_label", method]
                ].to_string(index=False)
            )



if __name__ == "__main__":
    main()
