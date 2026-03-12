import logging
import os
import json
import numpy as np
import faiss
from typing import List, Dict, Any, Optional
from app.config import FAISS_INDEX_PATH, EMBEDDINGS_PATH, ARTICLES_PATH

logger = logging.getLogger(__name__)


class FAISSIndex:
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
        self.index: Optional[faiss.Index] = None
        self.embeddings: Optional[np.ndarray] = None
        self.article_id_map: Dict[int, str] = {}
        self._load()

    def _load(self):
        if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(EMBEDDINGS_PATH):
            logger.info(f"Loading FAISS index from {FAISS_INDEX_PATH}...")
            self.index = faiss.read_index(FAISS_INDEX_PATH)
            self.embeddings = np.load(EMBEDDINGS_PATH)
            logger.info(
                f"FAISS index loaded: {self.index.ntotal} vectors, "
                f"embeddings shape: {self.embeddings.shape}"
            )
        else:
            logger.warning("FAISS index or embeddings not found. Run build scripts first.")
            dim = 384
            self.index = faiss.IndexFlatIP(dim)
            self.embeddings = np.empty((0, dim), dtype=np.float32)

        self._load_article_id_map()

    def _load_article_id_map(self):
        if os.path.exists(ARTICLES_PATH):
            try:
                with open(ARTICLES_PATH, "r", encoding="utf-8") as f:
                    articles = json.load(f)
                for art in articles:
                    eid = art.get("embeddingId")
                    aid = art.get("articleId")
                    if eid is not None and aid:
                        self.article_id_map[int(eid)] = aid
                logger.info(f"Article ID map loaded: {len(self.article_id_map)} mappings.")
            except Exception as e:
                logger.warning(f"Failed to load article ID map from {ARTICLES_PATH}: {e}")
        else:
            logger.warning(f"articles.json not found at {ARTICLES_PATH}. Article ID map is empty.")

    def set_article_id_map(self, mapping: Dict[int, str]):
        self.article_id_map = mapping

    def search(self, query_vector: np.ndarray, k: int = 50) -> List[Dict[str, Any]]:
        if self.index is None or self.index.ntotal == 0:
            logger.warning("FAISS index is empty. Returning empty results.")
            return []

        query = query_vector.reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(query)

        actual_k = min(k, self.index.ntotal)
        scores, indices = self.index.search(query, actual_k)

        results = []
        for i in range(actual_k):
            idx = int(indices[0][i])
            if idx < 0:
                continue
            score = float(scores[0][i])
            article_id = self.article_id_map.get(idx, f"art_{idx:05d}")
            results.append({
                "articleId": article_id,
                "score": score,
                "embeddingId": idx,
            })
        return results

    def add_article(self, embedding: np.ndarray, article_id: str) -> int:
        vec = embedding.reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(vec)
        new_idx = self.index.ntotal
        self.index.add(vec)
        self.embeddings = np.vstack([self.embeddings, vec]) if self.embeddings.shape[0] > 0 else vec
        self.article_id_map[new_idx] = article_id
        return new_idx

    def rebuild_index(self):
        if self.embeddings is None or self.embeddings.shape[0] == 0:
            logger.warning("No embeddings to rebuild index from.")
            return
        dim = self.embeddings.shape[1]
        new_index = faiss.IndexFlatIP(dim)
        normalized = self.embeddings.copy()
        faiss.normalize_L2(normalized)
        new_index.add(normalized)
        self.index = new_index
        logger.info(f"FAISS index rebuilt with {new_index.ntotal} vectors.")

    def save(self):
        faiss.write_index(self.index, FAISS_INDEX_PATH)
        np.save(EMBEDDINGS_PATH, self.embeddings)
        logger.info("FAISS index and embeddings saved.")

    def get_embedding(self, embedding_id: int) -> Optional[np.ndarray]:
        if self.embeddings is not None and 0 <= embedding_id < self.embeddings.shape[0]:
            return self.embeddings[embedding_id]
        return None
