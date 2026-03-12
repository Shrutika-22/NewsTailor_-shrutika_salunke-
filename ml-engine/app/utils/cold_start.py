import logging
from typing import List, Dict, Any
from app.database.mongodb import get_articles_collection, get_interactions_collection
from app.config import COLD_START_THRESHOLD

logger = logging.getLogger(__name__)


def is_cold_start(user: Dict[str, Any]) -> bool:
    interaction_count = user.get("interactionCount", 0)
    cold_start_complete = user.get("coldStartComplete", False)
    return not cold_start_complete and interaction_count < COLD_START_THRESHOLD


def get_popular_articles(limit: int = 50) -> List[Dict[str, Any]]:
    articles_col = get_articles_collection()
    cursor = articles_col.find(
        {},
        {"articleId": 1, "title": 1, "category": 1, "engagementScore": 1, "embeddingId": 1, "_id": 0},
    ).sort("engagementScore", -1).limit(limit)
    return list(cursor)


def get_cold_start_recommendations(user: Dict[str, Any], limit: int = 50) -> List[Dict[str, Any]]:
    preferred_topics = user.get("preferences", {}).get("topics", [])
    articles_col = get_articles_collection()

    if preferred_topics:
        topic_articles = list(
            articles_col.find(
                {"category": {"$in": preferred_topics}},
                {"articleId": 1, "title": 1, "category": 1, "engagementScore": 1, "embeddingId": 1, "_id": 0},
            ).sort("engagementScore", -1).limit(limit)
        )
        if len(topic_articles) >= limit // 2:
            logger.info(f"Cold start: returning {len(topic_articles)} topic-based articles for user.")
            return topic_articles

    popular = get_popular_articles(limit)
    logger.info(f"Cold start: returning {len(popular)} popular articles for user.")
    return popular


def get_user_interaction_count(user_id: str) -> int:
    interactions_col = get_interactions_collection()
    from bson import ObjectId

    try:
        uid = ObjectId(user_id)
    except Exception:
        uid = user_id
    count = interactions_col.count_documents({"userId": uid})
    return count
