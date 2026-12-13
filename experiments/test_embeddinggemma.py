
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer(
    "google/embeddinggemma-2",
    model_kwargs={
        "torch_dtype": "float32"
    },
    config_kwargs={
        "vision_config": None,
        "audio_config": None,
    },
)

resume = (
    "Developed REST APIs using Python and Flask. "
    "Used PostgreSQL for database queries and joins."
)

job = (
    "Seeking a backend developer with Python, Flask, "
    "REST API development, and SQL database experience."
)

resume_embedding = model.encode(
    resume,
    prompt_name="Document",
    normalize_embeddings=True,
)

job_embedding = model.encode(
    job,
    prompt_name="Document",
    normalize_embeddings=True,
)

similarity = np.dot(resume_embedding, job_embedding)

print("Embedding dimensions:", resume_embedding.shape)
print(f"Semantic similarity: {similarity:.4f}")
