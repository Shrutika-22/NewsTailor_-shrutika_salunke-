import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/newstailor")
DATABASE_NAME = os.getenv("DATABASE_NAME", "newstailor")
MODEL_NAME = os.getenv("MODEL_NAME", "all-MiniLM-L6-v2")
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "data/faiss_index.bin")
EMBEDDINGS_PATH = os.getenv("EMBEDDINGS_PATH", "data/embeddings.npy")
LDA_MODEL_PATH = os.getenv("LDA_MODEL_PATH", "data/lda_model.pkl")
SVD_MODEL_PATH = os.getenv("SVD_MODEL_PATH", "data/svd_model.pkl")
ARTICLES_PATH = os.getenv("ARTICLES_PATH", "data/articles.json")
DIVERSITY_ENTROPY_THRESHOLD = float(os.getenv("DIVERSITY_ENTROPY_THRESHOLD", "0.6"))
CF_DEFAULT_WEIGHT = float(os.getenv("CF_DEFAULT_WEIGHT", "0.7"))
CBF_DEFAULT_WEIGHT = float(os.getenv("CBF_DEFAULT_WEIGHT", "0.3"))
COLD_START_THRESHOLD = int(os.getenv("COLD_START_THRESHOLD", "20"))
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
