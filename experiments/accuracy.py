
import gc
import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import ndcg_score
from sentence_transformers import SentenceTransformer


def keyword_score(resume, job):
    resume_words = set(resume.lower().split())
    job_words = set(job.lower().split())

    if not job_words:
        return 0.0

    return len(resume_words & job_words) / len(job_words) * 100


def main():

    data = pd.read_csv("data/benchmark.csv")

    # Method 1: Keyword Matching
    data["keyword_score"] = data.apply(
        lambda row: keyword_score(
            row["resume_text"],
            row["job_text"]
        ),
        axis=1
    )

    # Method 2: TF-IDF Cosine Similarity
    text = (
        data["resume_text"].tolist()
        + data["job_text"].tolist()
    )

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(text)

    n = len(data)

    resume_vectors = vectors[:n]
    job_vectors = vectors[n:]

    data["tfidf_score"] = [
        cosine_similarity(
            resume_vectors[i],
            job_vectors[i]
        )[0][0] * 100
        for i in range(n)
    ]

    # Method 3: MiniLM Semantic Matching
    print("\nLoading MiniLM model...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    resume_embeddings = model.encode(
        data["resume_text"].tolist(),
        normalize_embeddings=True
    )

    job_embeddings = model.encode(
        data["job_text"].tolist(),
        normalize_embeddings=True
    )

    data["semantic_score"] = [
        float(resume_embeddings[i] @ job_embeddings[i]) * 100
        for i in range(n)
    ]

    print("MiniLM scores calculated.")

    # Release MiniLM from memory
    del model
    del resume_embeddings
    del job_embeddings
    gc.collect()

    # Method 4: EmbeddingGemma 2
    print("\nLoading EmbeddingGemma 2 model...")

    gemma_model = SentenceTransformer(
        "google/embeddinggemma-2",
        model_kwargs={
            "torch_dtype": "float32"
        },
        config_kwargs={
            "vision_config": None,
            "audio_config": None,
        }
    )

    gemma_resume_embeddings = gemma_model.encode(
        data["resume_text"].tolist(),
        prompt_name="Document",
        normalize_embeddings=True,
        batch_size=4
    )

    gemma_job_embeddings = gemma_model.encode(
        data["job_text"].tolist(),
        prompt_name="Document",
        normalize_embeddings=True,
        batch_size=4
    )

    data["embeddinggemma_score"] = [
        float(
            gemma_resume_embeddings[i]
            @ gemma_job_embeddings[i]
        ) * 100
        for i in range(n)
    ]

    print("EmbeddingGemma 2 scores calculated.")

    del gemma_model
    del gemma_resume_embeddings
    del gemma_job_embeddings
    gc.collect()

    # Display results
    print("\nMatching experiment results:")

    print(
        data[
            [
                "resume_text",
                "job_text",
                "relevance_label",
                "keyword_score",
                "tfidf_score",
                "semantic_score",
                "embeddinggemma_score"
            ]
        ].round(2).to_string(index=False)
    )

    # Save individual matching scores
    data.to_csv(
        "results/baseline_scores.csv",
        index=False
    )

    # Evaluate ranking quality
    methods = [
        "keyword_score",
        "tfidf_score",
        "semantic_score",
        "embeddinggemma_score"
    ]

    all_results = []

    print("\nRanking evaluation:")

    for job_id, group in data.groupby("job_id"):

        labels = group["relevance_label"].to_numpy()

        job_results = {
            "job_id": job_id
        }

        for method in methods:

            scores = group[method].to_numpy()

            ndcg_2 = ndcg_score(
                [labels],
                [scores],
                k=2
            )

            ndcg_5 = ndcg_score(
                [labels],
                [scores],
                k=5
            )

            job_results[f"{method}_ndcg2"] = ndcg_2
            job_results[f"{method}_ndcg5"] = ndcg_5

            print(
                f"Job: {job_id}, "
                f"Method: {method}, "
                f"nDCG@2: {ndcg_2:.4f}, "
                f"nDCG@5: {ndcg_5:.4f}"
            )

        all_results.append(job_results)

    # Calculate average metrics
    results_df = pd.DataFrame(all_results)

    print("\nMean nDCG scores across all jobs:")

    for method in methods:

        mean_ndcg2 = results_df[
            f"{method}_ndcg2"
        ].mean()

        mean_ndcg5 = results_df[
            f"{method}_ndcg5"
        ].mean()

        print(
            f"{method}: "
            f"nDCG@2 = {mean_ndcg2:.4f}, "
            f"nDCG@5 = {mean_ndcg5:.4f}"
        )

    # Save ranking evaluation
    results_df.to_csv(
        "results/ranking_evaluation.csv",
        index=False
    )

    print(
        "\nRanking metrics saved to "
        "results/ranking_evaluation.csv"
    )


if __name__ == "__main__":
    main()
