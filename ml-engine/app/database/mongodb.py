from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure
from app.config import MONGO_URI, DATABASE_NAME
import logging
import time

logger = logging.getLogger(__name__)

_client = None
_db = None


def get_client() -> MongoClient:
    global _client
    if _client is None:
        max_retries = 5
        for attempt in range(1, max_retries + 1):
            try:
                _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
                _client.admin.command("ping")
                logger.info("Connected to MongoDB successfully.")
                break
            except ConnectionFailure as e:
                logger.warning(f"MongoDB connection attempt {attempt}/{max_retries} failed: {e}")
                if attempt == max_retries:
                    raise
                time.sleep(5)
    return _client


def get_database():
    global _db
    if _db is None:
        client = get_client()
        _db = client[DATABASE_NAME]
        _ensure_indexes(_db)
    return _db


def _ensure_indexes(db):
    db.interactions.create_index(
        [("userId", ASCENDING), ("articleId", ASCENDING)],
        unique=True,
        name="user_article_unique",
    )
    db.interactions.create_index(
        [("userId", ASCENDING), ("timestamp", DESCENDING)],
        name="user_timeline",
    )
    db.interactions.create_index(
        [("articleId", ASCENDING), ("vote", ASCENDING)],
        name="article_votes",
    )
    db.articles.create_index([("articleId", ASCENDING)], unique=True, name="articleId_unique")
    db.articles.create_index(
        [("title", "text"), ("body", "text")],
        name="article_text_search",
    )
    db.articles.create_index([("category", ASCENDING)], name="category_idx")
    db.articles.create_index([("engagementScore", DESCENDING)], name="engagement_idx")
    db.users.create_index([("username", ASCENDING)], unique=True, name="username_unique")
    db.users.create_index([("email", ASCENDING)], unique=True, name="email_unique")
    db.topics.create_index([("topicId", ASCENDING)], unique=True, name="topicId_unique")
    db.recommendation_logs.create_index(
        [("userId", ASCENDING), ("timestamp", DESCENDING)],
        name="user_rec_timeline",
    )
    logger.info("MongoDB indexes ensured.")


def get_users_collection():
    return get_database()["users"]


def get_articles_collection():
    return get_database()["articles"]


def get_interactions_collection():
    return get_database()["interactions"]


def get_recommendation_logs_collection():
    return get_database()["recommendation_logs"]


def get_topics_collection():
    return get_database()["topics"]


def close_connection():
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
        logger.info("MongoDB connection closed.")
