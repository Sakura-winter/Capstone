import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def keyword_score(resume, job):

    resume_words = set(resume.lower().split())
    job_words = set(job.lower().split())

    if not job_words:
        return 0.0

    return len(resume_words & job_words) / len(job_words) * 100

def main():
    data = pd.read_csv("data/benchmark.csv")

    #Method 1: Keyword Matching
    data["keyword_score"] = data.apply(
        lambda row: keyword_score(row["resume_text"], row["job_text"]), axis=1,
    )

    #Method 2: TF-IDF Cosine Similarity
    text = data["resume_text"].tolist() + data["job_text"].tolist()
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(text)

    n = len(data)
    resume_vectors = vectors[:n]
    job_vectors = vectors[n:]

    data["tfidf_score"] = [
        cosine_similarity(resume_vectors[i], job_vectors[i])[0][0] * 100 for i in range(n)
    ]

    print(data[["resume_text", "job_text", "keyword_score", "tfidf_score"]].round(2).to_string(index=False))

    #save the results to a new CSV file for later analysis
    data.to_csv("results/baseline_scores.csv", index=False)

if __name__ == "__main__":
    main()