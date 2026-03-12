import logging
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer
from app.config import MODEL_NAME
import torch

logger = logging.getLogger(__name__)


class EmbeddingModel:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading sentence-transformer model '{MODEL_NAME}' on {self.device}...")
        self.model = SentenceTransformer(MODEL_NAME, device=self.device)
        logger.info(f"Model '{MODEL_NAME}' loaded successfully. Embedding dim: {self.model.get_sentence_embedding_dimension()}")

    def encode(self, text: str) -> np.ndarray:
        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return embedding.astype(np.float32)

    def encode_batch(self, texts: List[str], batch_size: int = 64) -> np.ndarray:
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            batch_size=batch_size,
            show_progress_bar=True,
        )
        return embeddings.astype(np.float32)

    @property
    def dimension(self) -> int:
        return self.model.get_sentence_embedding_dimension()
