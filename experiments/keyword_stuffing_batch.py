
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer


def keyword_score(resume, job):
    resume_words = set(resume.lower().split())
    job_words = set(job.lower().split())

    if not job_words:
        return 0.0

    return len(resume_words & job_words) / len(job_words) * 100


def main():
    data = pd.read_csv("data/benchmark.csv")

    # Add repeated job-description keywords without adding skills.
    data["stuffed_resume"] = data.apply(
        lambda row: row["resume_text"] + " " + " ".join(
            [word for word in row["job_text"].lower().split()
             if word.isalpha()] * 3
        ),
        axis=1,
    )

    original_texts = data["resume_text"].tolist()
    stuffed_texts = data["stuffed_resume"].tolist()
    job_texts = data["job_text"].tolist()

    # Method 1: Keyword matching
    data["keyword_original"] = [
        keyword_score(r, j)
        for r, j in zip(original_texts, job_texts)
    ]
    data["keyword_stuffed"] = [
        keyword_score(r, j)
        for r, j in zip(stuffed_texts, job_texts)
    ]

    # Method 2: TF-IDF, using one fixed vocabulary and IDF model
    all_texts = original_texts + stuffed_texts + job_texts
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(all_texts)

    n = len(data)
    original_vectors = vectors[:n]
    stuffed_vectors = vectors[n:2 * n]
    job_vectors = vectors[2 * n:]

    data["tfidf_original"] = [
        cosine_similarity(original_vectors[i], job_vectors[i])[0][0] * 100
        for i in range(n)
    ]
    data["tfidf_stuffed"] = [
        cosine_similarity(stuffed_vectors[i], job_vectors[i])[0][0] * 100
        for i in range(n)
    ]

    # Method 3: Sentence embeddings
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    original_embeddings = model.encode(
        original_texts, normalize_embeddings=True
    )
    stuffed_embeddings = model.encode(
        stuffed_texts, normalize_embeddings=True
    )
    job_embeddings = model.encode(
        job_texts, normalize_embeddings=True
    )

    data["semantic_original"] = [
        float(original_embeddings[i] @ job_embeddings[i]) * 100
        for i in range(n)
    ]
    data["semantic_stuffed"] = [
        float(stuffed_embeddings[i] @ job_embeddings[i]) * 100
        for i in range(n)
    ]

    # Calculate signed changes: stuffed score minus original score
    methods = ["keyword", "tfidf", "semantic"]

    for method in methods:
        data[f"{method}_change"] = (
            data[f"{method}_stuffed"] - data[f"{method}_original"]
        )

    print("\nMean score changes after keyword stuffing:")
    for method in methods:
        change = data[f"{method}_change"].mean()
        mean_absolute_change = data[f"{method}_change"].abs().mean()
        print(
            f"{method}: mean signed change = {change:+.2f}; "
            f"mean absolute change = {mean_absolute_change:.2f}"
        )

    output_columns = [
        "resume_id",
        "job_id",
        "relevance_label",
        "keyword_original",
        "keyword_stuffed",
        "keyword_change",
        "tfidf_original",
        "tfidf_stuffed",
        "tfidf_change",
        "semantic_original",
        "semantic_stuffed",
        "semantic_change",
    ]

    data[output_columns].to_csv(
        "results/keyword_stuffing_batch.csv", index=False
    )

    print("\nFirst 10 paired comparisons:")
    print(data[output_columns].head(10).round(2).to_string(index=False))
    print("\nSaved results to results/keyword_stuffing_batch.csv")


if __name__ == "__main__":
    main()
