import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from bson import ObjectId

from app.models.hybrid_engine import HybridEngine
from app.models.diversity_injector import DiversityInjector
from app.models.lda_model import LDAModel
from app.services.article_service import ArticleService
from app.services.user_service import UserService
from app.services.metrics_service import MetricsService
from app.database.mongodb import get_recommendation_logs_collection, get_interactions_collection

logger = logging.getLogger(__name__)
router = APIRouter(tags=["recommendations"])


class RecommendedArticle(BaseModel):
    articleId: str
    title: Optional[str] = None
    summary: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    politicalLean: Optional[str] = None
    imageUrl: Optional[str] = None
    publishedAt: Optional[str] = None
    tags: Optional[List[str]] = None
    cfScore: float = 0.0
    cbfScore: float = 0.0
    hybridScore: float = 0.0
    rank: int = 0
    topicId: int = 0
    injected: bool = False
    diversityContribution: Optional[str] = None


class RecommendationResponse(BaseModel):
    userId: str
    articles: List[RecommendedArticle]
    diversityScore: float
    ndcgScore: float
    coldStart: bool
    engineWeights: Dict[str, float]


@router.get("/recommend/{user_id}", response_model=RecommendationResponse)
async def get_recommendations(user_id: str, limit: int = Query(10, ge=1, le=50)):
    try:
        user_service = UserService()
        user = user_service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")

        weights = user.get("weights", {})
        cf_weight = weights.get("cfWeight", 0.7)
        cbf_weight = weights.get("cbfWeight", 0.3)

        hybrid = HybridEngine()
        result = hybrid.recommend(
            user_id=user_id,
            cf_weight=cf_weight,
            cbf_weight=cbf_weight,
            k=50,
            user=user,
        )

        candidates = result["articles"]
        cold_start = result["coldStart"]

        user_history_ids = user_service.get_user_history_article_ids(user_id)
        injector = DiversityInjector()
        final_articles = injector.inject(
            candidate_articles=candidates,
            user_history_ids=user_history_ids,
            top_n=limit,
        )

        article_service = ArticleService()
        article_ids = [a["articleId"] for a in final_articles]
        full_articles = article_service.get_articles_by_ids(article_ids)
        article_map = {a["articleId"]: a for a in full_articles}

        enriched = []
        for rec in final_articles:
            art_data = article_map.get(rec["articleId"], {})
            published = art_data.get("publishedAt")
            if published and hasattr(published, "isoformat"):
                published = published.isoformat()

            enriched.append(RecommendedArticle(
                articleId=rec["articleId"],
                title=art_data.get("title", ""),
                summary=art_data.get("summary", art_data.get("body", "")[:200]),
                source=art_data.get("source", ""),
                category=art_data.get("category", ""),
                politicalLean=art_data.get("politicalLean", "center"),
                imageUrl=art_data.get("imageUrl", ""),
                publishedAt=str(published) if published else "",
                tags=art_data.get("tags", []),
                cfScore=rec.get("cfScore", 0.0),
                cbfScore=rec.get("cbfScore", 0.0),
                hybridScore=rec.get("hybridScore", 0.0),
                rank=rec.get("rank", 0),
                topicId=rec.get("topicId", 0),
                injected=rec.get("injected", False),
                diversityContribution=rec.get("diversityContribution"),
            ))

        lda = LDAModel()
        topic_dist = lda.get_topic_distribution_from_ids(article_ids)
        diversity_score = DiversityInjector.get_diversity_score(topic_dist, lda.num_topics)

        interactions_col = get_interactions_collection()
        try:
            uid = ObjectId(user_id)
        except Exception:
            uid = user_id

        liked_ids = set()
        liked_interactions = list(interactions_col.find(
            {"userId": uid, "vote": 1},
            {"articleId": 1, "_id": 0},
        ))
        for interaction in liked_interactions:
            articles_col_check = article_service.collection
            art = articles_col_check.find_one({"_id": interaction["articleId"]}, {"articleId": 1})
            if art:
                liked_ids.add(art["articleId"])

        metrics = MetricsService()
        ndcg_score = metrics.compute_ndcg(article_ids, liked_ids, k=limit)

        rec_log = {
            "userId": uid if isinstance(uid, ObjectId) else user_id,
            "timestamp": datetime.utcnow(),
            "recommendedArticles": [
                {
                    "articleId": a.articleId,
                    "cfScore": a.cfScore,
                    "cbfScore": a.cbfScore,
                    "hybridScore": a.hybridScore,
                    "rank": a.rank,
                    "topicId": a.topicId,
                    "injected": a.injected,
                }
                for a in enriched
            ],
            "diversityScore": round(diversity_score, 4),
            "ndcgScore": round(ndcg_score, 4),
            "engineWeights": {
                "cfWeight": cf_weight,
                "cbfWeight": cbf_weight,
            },
            "coldStart": cold_start,
        }
        try:
            logs_col = get_recommendation_logs_collection()
            logs_col.insert_one(rec_log)
        except Exception as e:
            logger.error(f"Failed to log recommendation: {e}")

        return RecommendationResponse(
            userId=user_id,
            articles=enriched,
            diversityScore=round(diversity_score, 4),
            ndcgScore=round(ndcg_score, 4),
            coldStart=cold_start,
            engineWeights={"cfWeight": cf_weight, "cbfWeight": cbf_weight},
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recommendation error for user {user_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
