import logging
import os
import pickle
from typing import List, Dict, Any, Optional
from app.config import LDA_MODEL_PATH
from app.utils.preprocessing import tokenize

logger = logging.getLogger(__name__)


class LDAModel:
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
        self.model = None
        self.dictionary = None
        self.num_topics = 10
        self._load()

    def _load(self):
        if os.path.exists(LDA_MODEL_PATH):
            logger.info(f"Loading LDA model from {LDA_MODEL_PATH}...")
            with open(LDA_MODEL_PATH, "rb") as f:
                saved = pickle.load(f)
                self.model = saved["model"]
                self.dictionary = saved["dictionary"]
                self.num_topics = saved.get("num_topics", 10)
            logger.info(f"LDA model loaded with {self.num_topics} topics.")
        else:
            logger.warning(f"LDA model not found at {LDA_MODEL_PATH}. Run train_lda.py first.")

    def get_article_topics(self, article_body: str) -> List[Dict[str, Any]]:
        if self.model is None or self.dictionary is None:
            return [{"topicId": 0, "weight": 1.0}]

        tokens = tokenize(article_body)
        bow = self.dictionary.doc2bow(tokens)
        topic_dist = self.model.get_document_topics(bow, minimum_probability=0.01)

        result = []
        for topic_id, weight in topic_dist:
            result.append({
                "topicId": int(topic_id),
                "weight": round(float(weight), 4),
            })

        if not result:
            result.append({"topicId": 0, "weight": 1.0})

        return sorted(result, key=lambda x: x["weight"], reverse=True)

    def get_topic_distribution(self, article_bodies: List[str]) -> Dict[int, float]:
        if self.model is None or self.dictionary is None:
            return {0: 1.0}

        topic_counts: Dict[int, float] = {}
        total = 0.0

        for body in article_bodies:
            tokens = tokenize(body)
            bow = self.dictionary.doc2bow(tokens)
            topic_dist = self.model.get_document_topics(bow, minimum_probability=0.01)

            for topic_id, weight in topic_dist:
                topic_counts[topic_id] = topic_counts.get(topic_id, 0.0) + weight
                total += weight

        if total > 0:
            for tid in topic_counts:
                topic_counts[tid] /= total

        return topic_counts

    def get_topic_distribution_from_ids(self, article_ids: List[str]) -> Dict[int, float]:
        from app.database.mongodb import get_articles_collection

        articles_col = get_articles_collection()
        articles = list(articles_col.find(
            {"articleId": {"$in": article_ids}},
            {"ldaTopics": 1, "_id": 0},
        ))

        topic_counts: Dict[int, float] = {}
        total = 0.0

        for art in articles:
            lda_topics = art.get("ldaTopics", [])
            for t in lda_topics:
                tid = t.get("topicId", 0)
                w = t.get("weight", 0.0)
                topic_counts[tid] = topic_counts.get(tid, 0.0) + w
                total += w

        if total > 0:
            for tid in topic_counts:
                topic_counts[tid] /= total

        return topic_counts

    def get_topic_keywords(self, topic_id: int, top_n: int = 10) -> List[str]:
        if self.model is None:
            return []
        try:
            terms = self.model.show_topic(topic_id, topn=top_n)
            return [word for word, _ in terms]
        except Exception:
            return []
