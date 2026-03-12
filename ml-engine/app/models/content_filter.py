import logging
import numpy as np
from typing import List, Dict, Any
from app.models.faiss_index import FAISSIndex
from app.database.mongodb import get_interactions_collection, get_articles_collection

logger = logging.getLogger(__name__)


class ContentFilter:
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
        self.faiss_index = FAISSIndex()

    def get_recommendations(
        self, user_id: str, user_history_embeddings: List[np.ndarray] = None, k: int = 50
    ) -> List[Dict[str, Any]]:
        if user_history_embeddings is None or len(user_history_embeddings) == 0:
            user_history_embeddings = self._get_user_history_embeddings(user_id)

        if len(user_history_embeddings) == 0:
            logger.warning(f"No history embeddings for user {user_id}. Returning empty.")
            return []

        recent = user_history_embeddings[-10:] if len(user_history_embeddings) > 10 else user_history_embeddings

        query_vector = np.mean(np.array(recent), axis=0).astype(np.float32)

        results = self.faiss_index.search(query_vector, k=k)

        user_article_ids = self._get_user_interacted_ids(user_id)
        filtered = [r for r in results if r["articleId"] not in user_article_ids]

        return filtered[:k]

    def _get_user_history_embeddings(self, user_id: str) -> List[np.ndarray]:
        from bson import ObjectId

        interactions_col = get_interactions_collection()
        articles_col = get_articles_collection()

        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        recent_interactions = list(
            interactions_col.find(
                {"userId": uid, "vote": {"$gte": 0}},
                {"articleId": 1, "_id": 0},
            ).sort("timestamp", -1).limit(10)
        )

        if not recent_interactions:
            return []

        article_ids = [i["articleId"] for i in recent_interactions]
        articles = list(articles_col.find(
            {"_id": {"$in": article_ids}},
            {"embeddingId": 1, "_id": 0},
        ))

        embeddings = []
        for art in articles:
            eid = art.get("embeddingId")
            if eid is not None:
                emb = self.faiss_index.get_embedding(eid)
                if emb is not None:
                    embeddings.append(emb)

        return embeddings

    def _get_user_interacted_ids(self, user_id: str) -> set:
        from bson import ObjectId

        interactions_col = get_interactions_collection()
        articles_col = get_articles_collection()

        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        interactions = list(
            interactions_col.find(
                {"userId": uid},
                {"articleId": 1, "_id": 0},
            )
        )

        interacted_oids = {i["articleId"] for i in interactions}

        articles = list(articles_col.find(
            {"_id": {"$in": list(interacted_oids)}},
            {"articleId": 1, "_id": 0},
        ))

        return {a["articleId"] for a in articles}
