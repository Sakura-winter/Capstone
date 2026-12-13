
import gc
import pandas as pd
import numpy as np
import os
os.makedirs("results", exist_ok=True)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import ndcg_score

from sentence_transformers import SentenceTransformer


DATA_PATH = "data/real_resume_job_pairs.csv"


def keyword_score(resume, job):
    resume_words = set(str(resume).lower().split())
    job_words = set(str(job).lower().split())

    if not job_words:
        return 0.0

    return len(resume_words & job_words) / len(job_words)


def calculate_ndcg(group, method):
    labels = group["label"].to_numpy()
    scores = group[method].to_numpy()

    if len(group) < 2 or labels.max() == 0:
        return np.nan

    return ndcg_score([labels], [scores], k=min(5, len(group)))


def main():

    df = pd.read_csv(
        DATA_PATH,
        dtype={"job_id": str, "resume_id": str},
        low_memory=False
    )

    df = df.dropna(
        subset=["resume_text_clean", "job_description", "fit"]
    ).copy()

    # Convert categorical labels into graded relevance
    label_map = {
        "low": 0,
        "medium": 1,
        "high": 2
    }

    df["label"] = df["fit"].str.lower().map(label_map)

    if df["label"].isna().any():
        raise ValueError("Unexpected fit labels found.")

    resumes = df["resume_text_clean"].astype(str).tolist()
    jobs = df["job_description"].astype(str).tolist()

    print("Records:", len(df))
    print("Jobs:", df["job_id"].nunique())

    # Method 1: Keyword matching
    print("\nCalculating keyword scores...")

    df["keyword_score"] = [
        keyword_score(r, j)
        for r, j in zip(resumes, jobs)
    ]

    # Method 2: TF-IDF
    print("\nCalculating TF-IDF scores...")

    vectorizer = TfidfVectorizer(
        max_features=100000,
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    vectors = vectorizer.fit_transform(resumes + jobs)

    n = len(df)

    resume_vectors = vectors[:n]
    job_vectors = vectors[n:]

    df["tfidf_score"] = np.asarray(
        resume_vectors.multiply(job_vectors).sum(axis=1)
    ).ravel()

    del vectors, resume_vectors, job_vectors, vectorizer
    gc.collect()

    # Method 3: MiniLM
    print("\nLoading MiniLM...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    resume_embeddings = model.encode(
        resumes,
        normalize_embeddings=True,
        batch_size=16,
        show_progress_bar=True
    )

    job_embeddings = model.encode(
        jobs,
        normalize_embeddings=True,
        batch_size=16,
        show_progress_bar=True
    )

    df["minilm_score"] = np.sum(
        resume_embeddings * job_embeddings,
        axis=1
    )

    del model, resume_embeddings, job_embeddings
    gc.collect()

    # Method 4: EmbeddingGemma 2
    print("\nLoading EmbeddingGemma 2...")

    model = SentenceTransformer(
        "google/embeddinggemma-2",
        model_kwargs={"torch_dtype": "float32"},
        config_kwargs={"vision_config": None}
    )

    resume_embeddings = model.encode(
        resumes,
        prompt_name="Document",
        normalize_embeddings=True,
        batch_size=4,
        show_progress_bar=True
    )

    job_embeddings = model.encode(
        jobs,
        prompt_name="Document",
        normalize_embeddings=True,
        batch_size=4,
        show_progress_bar=True
    )

    df["gemma_score"] = np.sum(
        resume_embeddings * job_embeddings,
        axis=1
    )

    del model, resume_embeddings, job_embeddings
    gc.collect()

    # Save scores
    df.to_csv(
        "results/real_baseline_scores.csv",
        index=False
    )

    # Evaluate ranking per job
    methods = [
        "keyword_score",
        "tfidf_score",
        "minilm_score",
        "gemma_score"
    ]

    print("\nEvaluating rankings...")

    results = []

    for job_id, group in df.groupby("job_id"):

        if len(group) < 2:
            continue

        row = {
            "job_id": job_id,
            "job_domain": group["job_domain"].iloc[0],
            "candidate_count": len(group)
        }

        for method in methods:
            row[method + "_ndcg5"] = calculate_ndcg(
                group, method
            )

        results.append(row)

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        "results/real_ranking_evaluation.csv",
        index=False
    )

    print("\nMean nDCG@5:")
    print(results_df[[
        method + "_ndcg5" for method in methods
    ]].mean())

    print("\nResults saved.")


if __name__ == "__main__":
    main()

