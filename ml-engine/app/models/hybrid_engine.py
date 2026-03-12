import logging
import numpy as np
from typing import List, Dict, Any, Optional
from app.models.collaborative_filter import CollaborativeFilter
from app.models.content_filter import ContentFilter
from app.utils.cold_start import is_cold_start, get_cold_start_recommendations
from app.database.mongodb import get_users_collection, get_articles_collection
from app.config import CF_DEFAULT_WEIGHT, CBF_DEFAULT_WEIGHT

logger = logging.getLogger(__name__)


class HybridEngine:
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
        self.cf = CollaborativeFilter()
        self.cbf = ContentFilter()

    def recommend(
        self,
        user_id: str,
        cf_weight: float = CF_DEFAULT_WEIGHT,
        cbf_weight: float = CBF_DEFAULT_WEIGHT,
        k: int = 50,
        user: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if user is None:
            users_col = get_users_collection()
            from bson import ObjectId
            try:
                user = users_col.find_one({"_id": ObjectId(user_id)})
            except Exception:
                user = users_col.find_one({"username": user_id})

        cold_start = False
        if user and is_cold_start(user):
            cold_start = True
            logger.info(f"User {user_id} is in cold-start mode.")
            cold_articles = get_cold_start_recommendations(user, limit=k)
            candidate_ids = [a["articleId"] for a in cold_articles]

            cbf_results = self.cbf.get_recommendations(user_id, k=k)
            cbf_ids = [r["articleId"] for r in cbf_results]

            all_ids = list(dict.fromkeys(candidate_ids + cbf_ids))[:k]

            cbf_scores = {r["articleId"]: r["score"] for r in cbf_results}

            results = []
            for rank, aid in enumerate(all_ids):
                cbf_s = cbf_scores.get(aid, 0.0)
                results.append({
                    "articleId": aid,
                    "cfScore": 0.0,
                    "cbfScore": float(cbf_s),
                    "hybridScore": float(cbf_s),
                    "rank": rank + 1,
                })
            return {"articles": results, "coldStart": True}

        cbf_results = self.cbf.get_recommendations(user_id, k=k)
        cbf_dict = {r["articleId"]: r["score"] for r in cbf_results}

        candidate_ids = list(cbf_dict.keys())

        if not candidate_ids:
            articles_col = get_articles_collection()
            popular = list(
                articles_col.find({}, {"articleId": 1, "_id": 0})
                .sort("engagementScore", -1)
                .limit(k)
            )
            candidate_ids = [a["articleId"] for a in popular]

        cf_scores = self.cf.get_scores(user_id, candidate_ids)

        cf_values = list(cf_scores.values())
        cbf_values = [cbf_dict.get(aid, 0.0) for aid in candidate_ids]

        cf_norm = self._normalize(cf_values)
        cbf_norm = self._normalize(cbf_values)

        results = []
        for i, aid in enumerate(candidate_ids):
            cf_s = cf_norm[i]
            cbf_s = cbf_norm[i]
            hybrid = (cf_weight * cf_s) + (cbf_weight * cbf_s)
            results.append({
                "articleId": aid,
                "cfScore": round(float(cf_s), 4),
                "cbfScore": round(float(cbf_s), 4),
                "hybridScore": round(float(hybrid), 4),
            })

        results.sort(key=lambda x: x["hybridScore"], reverse=True)

        for rank, r in enumerate(results):
            r["rank"] = rank + 1

        return {"articles": results[:k], "coldStart": cold_start}

    @staticmethod
    def _normalize(values: List[float]) -> List[float]:
        if not values:
            return []
        arr = np.array(values, dtype=np.float64)
        min_val = arr.min()
        max_val = arr.max()
        if max_val - min_val < 1e-9:
            return [0.5] * len(values)
        normalized = (arr - min_val) / (max_val - min_val)
        return normalized.tolist()
