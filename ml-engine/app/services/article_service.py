import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from bson import ObjectId
from app.database.mongodb import get_articles_collection

logger = logging.getLogger(__name__)


class ArticleService:
    def __init__(self):
        self.collection = get_articles_collection()

    def get_article_by_id(self, article_id: str) -> Optional[Dict[str, Any]]:
        article = self.collection.find_one({"articleId": article_id})
        if article:
            article["_id"] = str(article["_id"])
        return article

    def get_article_by_id_raw(self, article_id: str) -> Optional[Dict[str, Any]]:
        """Returns article with original ObjectId _id (for internal use)."""
        return self.collection.find_one({"articleId": article_id})

    def get_articles_by_ids(self, article_ids: List[str]) -> List[Dict[str, Any]]:
        articles = list(self.collection.find({"articleId": {"$in": article_ids}}))
        for a in articles:
            a["_id"] = str(a["_id"])
        id_map = {a["articleId"]: a for a in articles}
        return [id_map[aid] for aid in article_ids if aid in id_map]

    def get_articles_by_category(self, category: str, limit: int = 50) -> List[Dict[str, Any]]:
        articles = list(
            self.collection.find({"category": category})
            .sort("publishedAt", -1)
            .limit(limit)
        )
        for a in articles:
            a["_id"] = str(a["_id"])
        return articles

    def get_trending(self, limit: int = 20) -> List[Dict[str, Any]]:
        articles = list(
            self.collection.find()
            .sort("engagementScore", -1)
            .limit(limit)
        )
        for a in articles:
            a["_id"] = str(a["_id"])
        return articles

    def update_engagement(self, article_id: str, vote: int) -> bool:
        result = self.collection.update_one(
            {"articleId": article_id},
            {
                "$inc": {"engagementScore": vote, "viewCount": 1},
            },
        )
        return result.modified_count > 0

    def get_article_count(self) -> int:
        return self.collection.count_documents({})

    def insert_article(self, article: Dict[str, Any]) -> str:
        article["createdAt"] = article.get("createdAt", datetime.utcnow())
        result = self.collection.insert_one(article)
        return str(result.inserted_id)

    def bulk_insert(self, articles: List[Dict[str, Any]]) -> int:
        if not articles:
            return 0
        result = self.collection.insert_many(articles)
        return len(result.inserted_ids)
