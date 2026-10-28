import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import ndcg_score
from sentence_transformers import SentenceTransformer

def keyword_score(resume, job):
    """
    Calculate the keyword matching score between a resume and a job description.
    The score is the percentage of unique words in the job description that are also found in the resume.
    Uses two methods: keyword matching and TF-IDF cosine similarity.
    and returns the scores for both methods.
    
    Args:
        resume (str): The text of the resume.
        job (str): The text of the job description.

    Returns:
        tuple: A tuple containing the keyword matching score and the TF-IDF cosine similarity score.
    """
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

    #Method 3:  Semantic matching using sentence embeddings
    print("\nLoading sentence embedding model...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    # Generate sentence embeddings for the resume and job text
    resume_embeddings = model.encode(data["resume_text"].tolist(),normalize_embeddings=True)
    job_embeddings = model.encode(data["job_text"].tolist(),normalize_embeddings=True)
    
    #Normalize embeddinngs allow cosine similarity via dot product
    data["semantic_score"] = [
        float(resume_embeddings[i] @ job_embeddings[i]) * 100 \
            for i in range(len(data))
            
        ]
    print("Sementic matching scores calculated.")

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
            ]
        ].round(2).to_string(index=False)
    )

    #save the results to a new CSV file for later analysis
    data.to_csv("results/baseline_scores.csv", index=False)
    
    # Evaluate ranking quality at different cutoffs
    methods = [
        "keyword_score",
        "tfidf_score",
        "semantic_score",
    ]

    all_results = []

    print("\nRanking evaluation:")

    for job_id, group in data.groupby("job_id"):
        labels = group["relevance_label"].to_numpy()
        job_results = {"job_id": job_id}

        for method in methods:
            scores = group[method].to_numpy()

            ndcg_2 = ndcg_score([labels], [scores], k=2)
            ndcg_5 = ndcg_score([labels], [scores], k=5)

            # Store both metrics for this job and method
            job_results[f"{method}_ndcg2"] = ndcg_2
            job_results[f"{method}_ndcg5"] = ndcg_5

            print(
                f"Job ID: {job_id}, Method: {method}, "
                f"nDCG@2: {ndcg_2:.4f}, "
                f"nDCG@5: {ndcg_5:.4f}"
            )

        # Append one complete result row per job
        all_results.append(job_results)

    # Calculate averages only after all jobs are evaluated
    results_df = pd.DataFrame(all_results)

    print("\nMean nDCG scores across all jobs:")

    for method in methods:
        mean_ndcg2 = results_df[f"{method}_ndcg2"].mean()
        mean_ndcg5 = results_df[f"{method}_ndcg5"].mean()

        print(
            f"{method}: "
            f"nDCG@2 = {mean_ndcg2:.4f}, "
            f"nDCG@5 = {mean_ndcg5:.4f}"
        )

    results_df.to_csv("results/ranking_evaluation.csv", index=False)
    print("\nRanking metrics saved to results/ranking_evaluation.csv")

    # #Evaluate ranking quality seprately for each job
    # print("\nRanking evaluation (nDCG@2):")
    
    # for job_id, group in data.groupby("job_id"):
    #     labels = group["relevance_label"].to_numpy()
    
    #     for method in ["keyword_score", "tfidf_score", "semantic_score"]:
    #         scores = group[method].to_numpy()
    
    #         score = ndcg_score(
    #             [labels],
    #             [scores],
    #             k=2
    #        )
    #         print(f"Job ID: {job_id}, Method: {method}, nDCG@2: {score:.4f}")
    
if __name__ == "__main__":
    main() 