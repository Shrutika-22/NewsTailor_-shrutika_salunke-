import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict
from bson import ObjectId

from app.database.mongodb import get_interactions_collection
from app.services.article_service import ArticleService
from app.services.user_service import UserService
from app.models.collaborative_filter import CollaborativeFilter

logger = logging.getLogger(__name__)
router = APIRouter(tags=["feedback"])


class FeedbackRequest(BaseModel):
    userId: str
    articleId: str
    vote: int  # +1 = like, -1 = dislike, 0 = view
    readDuration: Optional[float] = 0.0
    sessionId: Optional[str] = ""


class FeedbackResponse(BaseModel):
    success: bool
    message: str
    newWeights: Dict[str, float]
    interactionCount: int
    coldStartComplete: bool


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(feedback: FeedbackRequest):
    try:
        if feedback.vote not in (-1, 0, 1):
            raise HTTPException(status_code=400, detail="Vote must be -1, 0, or 1")

        user_service = UserService()
        user = user_service.get_user(feedback.userId)
        if not user:
            raise HTTPException(status_code=404, detail=f"User {feedback.userId} not found")

        article_service = ArticleService()
        article = article_service.get_article_by_id_raw(feedback.articleId)
        if not article:
            raise HTTPException(status_code=404, detail=f"Article {feedback.articleId} not found")

        interactions_col = get_interactions_collection()

        try:
            user_oid = ObjectId(feedback.userId)
        except Exception:
            user_oid = feedback.userId

        article_oid = article["_id"]

        interaction_doc = {
            "userId": user_oid,
            "articleId": article_oid,
            "vote": feedback.vote,
            "timestamp": datetime.utcnow(),
            "sessionId": feedback.sessionId or "",
            "readDuration": feedback.readDuration or 0.0,
            "source": "feed",
        }

        try:
            interactions_col.update_one(
                {"userId": user_oid, "articleId": article_oid},
                {"$set": interaction_doc},
                upsert=True,
            )
        except Exception as e:
            logger.error(f"Failed to upsert interaction: {e}")
            raise HTTPException(status_code=500, detail="Failed to save interaction")

        if feedback.vote != 0:
            article_service.update_engagement(feedback.articleId, feedback.vote)

        count_info = user_service.update_interaction_count(feedback.userId)

        new_weights = user_service.adjust_weights_from_feedback(
            feedback.userId, feedback.vote
        )

        if feedback.vote != 0:
            try:
                cf = CollaborativeFilter()
                cf.record_interaction()
            except Exception as e:
                logger.warning(f"CF interaction recording failed: {e}")

        return FeedbackResponse(
            success=True,
            message="Feedback recorded successfully",
            newWeights=new_weights,
            interactionCount=count_info["interactionCount"],
            coldStartComplete=count_info["coldStartComplete"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Feedback error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
