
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

    # Two selected keywords per job.
    stuffing_terms = {
        "J1": ["Python", "SQL"],
        "J2": ["AWS", "Docker"],
        "J3": ["SQL", "PostgreSQL"],
        "J4": ["Python", "pandas"],
    }

    # Fit TF-IDF once, using only original resumes and job descriptions.
    original_resumes = data["resume_text"].tolist()
    jobs = data["job_text"].tolist()

    vectorizer = TfidfVectorizer()
    vectorizer.fit(original_resumes + jobs)

    job_vectors = vectorizer.transform(jobs)

    print("\nLoading sentence embedding model...")
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    job_embeddings = model.encode(
        jobs,
        normalize_embeddings=True,
    )

    results = []

    # Test original text and three stuffing levels.
    for i, row in data.iterrows():
        original = row["resume_text"]
        job = row["job_text"]
        terms = stuffing_terms[row["job_id"]]

        for repeats in [0, 1, 3, 5]:
            added_text = " ".join(terms * repeats)
            modified = (original + " " + added_text).strip()

            # Keyword score
            k_score = keyword_score(modified, job)

            # Fixed TF-IDF vocabulary and IDF weights
            resume_vector = vectorizer.transform([modified])
            t_score = (
                cosine_similarity(
                    resume_vector, job_vectors[i]
                )[0][0] * 100
            )

            # Semantic score
            embedding = model.encode(
                [modified],
                normalize_embeddings=True,
            )[0]
            s_score = float(embedding @ job_embeddings[i]) * 100

            results.append({
                "resume_id": row["resume_id"],
                "job_id": row["job_id"],
                "relevance_label": row["relevance_label"],
                "repeats_per_keyword": repeats,
                "keyword_score": k_score,
                "tfidf_score": t_score,
                "semantic_score": s_score,
            })

    result_df = pd.DataFrame(results)

    print("\nMean scores by stuffing level:")
    summary = result_df.groupby(
        "repeats_per_keyword"
    )[
        ["keyword_score", "tfidf_score", "semantic_score"]
    ].mean().round(2)

    print(summary.to_string())

    result_df.to_csv(
        "results/keyword_stuffing_levels.csv",
        index=False,
    )

    print("\nSaved to results/keyword_stuffing_levels.csv")


if __name__ == "__main__":
    main()
