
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
    job = "Python SQL Flask backend API development"

    original_resume = "Python SQL Flask REST APIs backend development"

    stuffed_resume = (
        original_resume
        + " Python Python SQL SQL Flask Flask"
    )

    # Keyword matching
    original_keyword = keyword_score(original_resume, job)
    stuffed_keyword = keyword_score(stuffed_resume, job)

    # TF-IDF: fit on the same fixed set of texts for a fair comparison
    texts = [original_resume, stuffed_resume, job]
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(texts)

    original_tfidf = (
        cosine_similarity(vectors[0], vectors[2])[0][0] * 100
    )
    stuffed_tfidf = (
        cosine_similarity(vectors[1], vectors[2])[0][0] * 100
    )

    # Semantic similarity
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
    )

    original_semantic = float(embeddings[0] @ embeddings[2]) * 100
    stuffed_semantic = float(embeddings[1] @ embeddings[2]) * 100

    results = pd.DataFrame([
        {
            "version": "Original",
            "keyword_score": original_keyword,
            "tfidf_score": original_tfidf,
            "semantic_score": original_semantic,
        },
        {
            "version": "Keyword stuffed",
            "keyword_score": stuffed_keyword,
            "tfidf_score": stuffed_tfidf,
            "semantic_score": stuffed_semantic,
        },
    ])

    print("\nControlled keyword-stuffing experiment:")
    print(results.round(2).to_string(index=False))

    print("\nScore changes after keyword stuffing:")
    for method in [
        "keyword_score",
        "tfidf_score",
        "semantic_score",
    ]:
        change = results.loc[1, method] - results.loc[0, method]
        print(f"{method}: {change:+.2f} points")

    results.to_csv(
        "results/keyword_stuffing.csv",
        index=False,
    )

    print("\nSaved results to results/keyword_stuffing.csv")


if __name__ == "__main__":
    main()
