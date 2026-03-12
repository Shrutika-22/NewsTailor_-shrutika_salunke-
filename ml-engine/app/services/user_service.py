import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from bson import ObjectId
from pymongo import ReturnDocument
from app.database.mongodb import get_users_collection, get_interactions_collection
from app.config import CF_DEFAULT_WEIGHT, CBF_DEFAULT_WEIGHT, COLD_START_THRESHOLD

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self):
        self.users_col = get_users_collection()
        self.interactions_col = get_interactions_collection()

    def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        try:
            user = self.users_col.find_one({"_id": ObjectId(user_id)})
        except Exception:
            user = self.users_col.find_one({"username": user_id})

        if user:
            user["_id"] = str(user["_id"])
        return user

    def create_user(self, username: str, email: str, password_hash: str, preferences: Dict = None) -> str:
        user_doc = {
            "username": username,
            "email": email,
            "passwordHash": password_hash,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
            "preferences": preferences or {
                "topics": [],
                "sources": [],
                "politicalLean": "center",
            },
            "interactionCount": 0,
            "coldStartComplete": False,
            "weights": {
                "cfWeight": CF_DEFAULT_WEIGHT,
                "cbfWeight": CBF_DEFAULT_WEIGHT,
            },
            "lastActive": datetime.utcnow(),
        }
        result = self.users_col.insert_one(user_doc)
        return str(result.inserted_id)

    def update_interaction_count(self, user_id: str, increment: int = 1) -> Dict[str, Any]:
        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        result = self.users_col.find_one_and_update(
            {"_id": uid},
            {
                "$inc": {"interactionCount": increment},
                "$set": {"lastActive": datetime.utcnow()},
            },
            return_document=ReturnDocument.AFTER,
        )

        if result and result.get("interactionCount", 0) >= COLD_START_THRESHOLD:
            self.users_col.update_one(
                {"_id": uid},
                {"$set": {"coldStartComplete": True}},
            )

        return {
            "interactionCount": result.get("interactionCount", 0) if result else 0,
            "coldStartComplete": (result.get("interactionCount", 0) >= COLD_START_THRESHOLD) if result else False,
        }

    def update_weights(self, user_id: str, cf_weight: float, cbf_weight: float) -> bool:
        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        result = self.users_col.update_one(
            {"_id": uid},
            {
                "$set": {
                    "weights.cfWeight": round(cf_weight, 4),
                    "weights.cbfWeight": round(cbf_weight, 4),
                    "updatedAt": datetime.utcnow(),
                },
            },
        )
        return result.modified_count > 0

    def adjust_weights_from_feedback(self, user_id: str, vote: int, lr: float = 0.01) -> Dict[str, float]:
        user = self.get_user(user_id)
        if not user:
            return {"cfWeight": CF_DEFAULT_WEIGHT, "cbfWeight": CBF_DEFAULT_WEIGHT}

        weights = user.get("weights", {})
        cf_weight = weights.get("cfWeight", CF_DEFAULT_WEIGHT)
        cbf_weight = weights.get("cbfWeight", CBF_DEFAULT_WEIGHT)

        if vote == 1:
            cf_weight = min(0.8, cf_weight + lr)
            cbf_weight = max(0.2, cbf_weight - lr)
        elif vote == -1:
            cf_weight = max(0.5, cf_weight - lr)
            cbf_weight = min(0.5, cbf_weight + lr)

        total = cf_weight + cbf_weight
        cf_weight /= total
        cbf_weight /= total

        self.update_weights(user_id, cf_weight, cbf_weight)
        return {"cfWeight": round(cf_weight, 4), "cbfWeight": round(cbf_weight, 4)}

    def get_user_history_article_ids(self, user_id: str, limit: int = 50) -> List[str]:
        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        interactions = list(
            self.interactions_col.find(
                {"userId": uid},
                {"articleId": 1, "_id": 0},
            ).sort("timestamp", -1).limit(limit)
        )

        from app.database.mongodb import get_articles_collection
        article_oids = [i["articleId"] for i in interactions]
        articles = list(get_articles_collection().find(
            {"_id": {"$in": article_oids}},
            {"articleId": 1, "_id": 0},
        ))
        return [a["articleId"] for a in articles]
