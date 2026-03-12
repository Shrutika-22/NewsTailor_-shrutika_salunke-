import logging
import math
from typing import List, Dict, Any, Optional
from app.models.lda_model import LDAModel
from app.database.mongodb import get_articles_collection
from app.config import DIVERSITY_ENTROPY_THRESHOLD

logger = logging.getLogger(__name__)


class DiversityInjector:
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
        self.lda = LDAModel()

    def inject(
        self,
        candidate_articles: List[Dict[str, Any]],
        user_history_ids: List[str],
        top_n: int = 10,
    ) -> List[Dict[str, Any]]:
        if len(candidate_articles) <= top_n:
            for art in candidate_articles:
                art["injected"] = False
            return candidate_articles

        top_candidates = candidate_articles[:top_n]
        remaining = candidate_articles[top_n:]

        candidate_ids = [a["articleId"] for a in top_candidates]
        topic_dist = self.lda.get_topic_distribution_from_ids(candidate_ids)

        entropy = self.compute_entropy(topic_dist)
        logger.info(f"Current feed entropy: {entropy:.4f} (threshold: {DIVERSITY_ENTROPY_THRESHOLD})")

        for art in top_candidates:
            art["injected"] = False
            art_topics = self._get_article_dominant_topic(art["articleId"])
            art["topicId"] = art_topics

        if entropy < DIVERSITY_ENTROPY_THRESHOLD:
            logger.info("Filter bubble detected! Injecting diversity articles...")

            all_topic_ids = set(range(self.lda.num_topics))
            represented_topics = set(topic_dist.keys())
            underrepresented = all_topic_ids - represented_topics

            for tid, weight in topic_dist.items():
                if weight < 0.10:
                    underrepresented.add(tid)

            if underrepresented:
                diversity_articles = self._find_diversity_articles(
                    underrepresented, remaining, user_history_ids, count=3
                )

                if diversity_articles:
                    num_to_replace = min(len(diversity_articles), 3)
                    top_candidates = top_candidates[: top_n - num_to_replace]

                    for art in diversity_articles[:num_to_replace]:
                        art["injected"] = True
                        art["diversityContribution"] = "underrepresented_topic"
                        art_topics = self._get_article_dominant_topic(art["articleId"])
                        art["topicId"] = art_topics

                    top_candidates.extend(diversity_articles[:num_to_replace])
                    logger.info(f"Injected {num_to_replace} diversity articles.")

        final_topic_dist = self.lda.get_topic_distribution_from_ids(
            [a["articleId"] for a in top_candidates]
        )
        new_entropy = self.compute_entropy(final_topic_dist)
        logger.info(f"Post-injection entropy: {new_entropy:.4f}")

        for rank, art in enumerate(top_candidates):
            art["rank"] = rank + 1
            if "diversityContribution" not in art:
                art["diversityContribution"] = None

        return top_candidates

    def _find_diversity_articles(
        self,
        underrepresented_topics: set,
        remaining_candidates: List[Dict[str, Any]],
        user_history_ids: List[str],
        count: int = 3,
    ) -> List[Dict[str, Any]]:
        articles_col = get_articles_collection()
        diversity_articles = []

        remaining_ids = [a["articleId"] for a in remaining_candidates]
        if remaining_ids:
            remaining_db = list(articles_col.find(
                {"articleId": {"$in": remaining_ids}},
                {"articleId": 1, "ldaTopics": 1, "engagementScore": 1, "_id": 0},
            ))

            for art_db in remaining_db:
                lda_topics = art_db.get("ldaTopics", [])
                for t in lda_topics:
                    if t["topicId"] in underrepresented_topics and t["weight"] > 0.3:
                        matching_candidate = next(
                            (c for c in remaining_candidates if c["articleId"] == art_db["articleId"]),
                            None,
                        )
                        if matching_candidate and art_db["articleId"] not in user_history_ids:
                            diversity_articles.append(matching_candidate)
                            break

                if len(diversity_articles) >= count:
                    break

        if len(diversity_articles) < count:
            for topic_id in underrepresented_topics:
                if len(diversity_articles) >= count:
                    break

                db_articles = list(articles_col.find(
                    {
                        "ldaTopics.topicId": topic_id,
                        "articleId": {"$nin": user_history_ids + [a["articleId"] for a in diversity_articles]},
                    },
                    {"articleId": 1, "engagementScore": 1, "_id": 0},
                ).sort("engagementScore", -1).limit(count - len(diversity_articles)))

                for art_db in db_articles:
                    diversity_articles.append({
                        "articleId": art_db["articleId"],
                        "cfScore": 0.0,
                        "cbfScore": 0.0,
                        "hybridScore": 0.0,
                    })

        return diversity_articles[:count]

    def _get_article_dominant_topic(self, article_id: str) -> int:
        articles_col = get_articles_collection()
        art = articles_col.find_one(
            {"articleId": article_id},
            {"ldaTopics": 1, "_id": 0},
        )
        if art and art.get("ldaTopics"):
            sorted_topics = sorted(art["ldaTopics"], key=lambda x: x["weight"], reverse=True)
            return sorted_topics[0]["topicId"]
        return 0

    @staticmethod
    def compute_entropy(topic_distribution: Dict[int, float]) -> float:
        if not topic_distribution:
            return 0.0

        total = sum(topic_distribution.values())
        if total <= 0:
            return 0.0

        entropy = 0.0
        for count in topic_distribution.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)

        return entropy

    @staticmethod
    def get_diversity_score(final_articles_topic_dist: Dict[int, float], num_topics: int = 10) -> float:
        if not final_articles_topic_dist or num_topics <= 1:
            return 0.0

        entropy = DiversityInjector.compute_entropy(final_articles_topic_dist)
        max_entropy = math.log2(num_topics)

        if max_entropy <= 0:
            return 0.0

        return min(entropy / max_entropy, 1.0)
