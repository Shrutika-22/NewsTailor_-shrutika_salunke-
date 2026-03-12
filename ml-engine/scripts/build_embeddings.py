"""
Build sentence embeddings for all articles using all-MiniLM-L6-v2.
Encodes title + first 200 chars of body. Saves as data/embeddings.npy.
"""
import json
import os
import numpy as np
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
ARTICLES_PATH = os.path.join(DATA_DIR, "articles.json")
EMBEDDINGS_PATH = os.path.join(DATA_DIR, "embeddings.npy")
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 128


def prepare_text(article: dict) -> str:
    title = article.get("title", "")
    body = article.get("body", "")
    summary = body[:200].rsplit(" ", 1)[0] if len(body) > 200 else body
    return f"{title} {summary}"


def main():
    print(f"Loading articles from {ARTICLES_PATH}...")
    with open(ARTICLES_PATH, "r", encoding="utf-8") as f:
        articles = json.load(f)

    print(f"Loaded {len(articles)} articles.")
    print(f"Loading model '{MODEL_NAME}'...")
    model = SentenceTransformer(MODEL_NAME)
    print(f"Model loaded. Embedding dimension: {model.get_sentence_embedding_dimension()}")

    texts = [prepare_text(a) for a in articles]

    print(f"Encoding {len(texts)} texts in batches of {BATCH_SIZE}...")
    all_embeddings = []
    for i in tqdm(range(0, len(texts), BATCH_SIZE), desc="Encoding batches"):
        batch = texts[i:i + BATCH_SIZE]
        batch_embeddings = model.encode(
            batch,
            convert_to_numpy=True,
            normalize_embeddings=True,
            batch_size=BATCH_SIZE,
            show_progress_bar=False,
        )
        all_embeddings.append(batch_embeddings)

    embeddings = np.vstack(all_embeddings).astype(np.float32)
    print(f"Embeddings shape: {embeddings.shape}")

    os.makedirs(DATA_DIR, exist_ok=True)
    np.save(EMBEDDINGS_PATH, embeddings)
    print(f"Embeddings saved to {EMBEDDINGS_PATH}")
    print(f"File size: {os.path.getsize(EMBEDDINGS_PATH) / (1024 * 1024):.1f} MB")


if __name__ == "__main__":
    main()
