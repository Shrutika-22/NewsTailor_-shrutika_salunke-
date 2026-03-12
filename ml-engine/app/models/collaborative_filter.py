import logging
import os
import pickle
from typing import Dict, List, Any, Optional
import numpy as np
from app.config import SVD_MODEL_PATH
from app.database.mongodb import get_interactions_collection, get_articles_collection

logger = logging.getLogger(__name__)


class CollaborativeFilter:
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
        self.algo = None
        self.trainset = None
        self._new_interactions_since_train = 0
        self._load_or_train()

    def _load_or_train(self):
        if os.path.exists(SVD_MODEL_PATH):
            logger.info(f"Loading SVD model from {SVD_MODEL_PATH}...")
            with open(SVD_MODEL_PATH, "rb") as f:
                saved = pickle.load(f)
                self.algo = saved["algo"]
                self.trainset = saved.get("trainset")
            logger.info("SVD model loaded successfully.")
        else:
            logger.info("No saved SVD model found. Training new model...")
            self._train_from_db()

    def _train_from_db(self):
        try:
            from surprise import SVD, Dataset, Reader
            import pandas as pd

            interactions_col = get_interactions_collection()
            raw = list(interactions_col.find(
                {"vote": {"$ne": 0}},
                {"userId": 1, "articleId": 1, "vote": 1, "_id": 0},
            ))

            if len(raw) < 10:
                logger.warning("Too few interactions to train SVD. Using empty model.")
                self.algo = SVD(n_factors=50, n_epochs=20, lr_all=0.005, reg_all=0.02)
                return

            rows = []
            for r in raw:
                rows.append({
                    "userId": str(r["userId"]),
                    "articleId": str(r["articleId"]),
                    "rating": float(r["vote"]),
                })

            df = pd.DataFrame(rows)
            reader = Reader(rating_scale=(-1, 1))
            data = Dataset.load_from_df(df[["userId", "articleId", "rating"]], reader)
            self.trainset = data.build_full_trainset()

            self.algo = SVD(n_factors=50, n_epochs=20, lr_all=0.005, reg_all=0.02)
            self.algo.fit(self.trainset)
            self._save()
            logger.info(f"SVD model trained on {len(rows)} interactions.")
        except Exception as e:
            logger.error(f"Failed to train SVD model: {e}")
            from surprise import SVD
            self.algo = SVD(n_factors=50, n_epochs=20, lr_all=0.005, reg_all=0.02)

    def _save(self):
        os.makedirs(os.path.dirname(SVD_MODEL_PATH) if os.path.dirname(SVD_MODEL_PATH) else "data", exist_ok=True)
        with open(SVD_MODEL_PATH, "wb") as f:
            pickle.dump({"algo": self.algo, "trainset": self.trainset}, f)
        logger.info(f"SVD model saved to {SVD_MODEL_PATH}.")

    def get_scores(self, user_id: str, candidate_article_ids: List[str]) -> Dict[str, float]:
        scores = {}
        if self.algo is None or self.trainset is None:
            for aid in candidate_article_ids:
                scores[aid] = 0.0
            return scores

        for aid in candidate_article_ids:
            try:
                pred = self.algo.predict(str(user_id), str(aid))
                scores[aid] = float(pred.est)
            except Exception:
                scores[aid] = 0.0
        return scores

    def retrain(self, new_interactions: Optional[List[Dict]] = None):
        self._train_from_db()
        self._new_interactions_since_train = 0
        logger.info("SVD model retrained successfully.")

    def record_interaction(self):
        self._new_interactions_since_train += 1
        if self._new_interactions_since_train >= 50:
            logger.info("50 new interactions reached. Triggering SVD retrain...")
            self.retrain()

    def handle_cold_start(self, user_id: str) -> List[str]:
        articles_col = get_articles_collection()
        popular = list(
            articles_col.find(
                {},
                {"articleId": 1, "_id": 0},
            ).sort("engagementScore", -1).limit(50)
        )
        return [a["articleId"] for a in popular]
