import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.health import router as health_router
from app.routes.recommend import router as recommend_router
from app.routes.feedback import router as feedback_router
from app.config import HOST, PORT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting NewsTailor ML Engine...")
    try:
        from app.database.mongodb import get_database
        get_database()
        logger.info("MongoDB connection established.")
    except Exception as e:
        logger.warning(f"MongoDB not available at startup: {e}")

    try:
        from app.models.faiss_index import FAISSIndex
        fi = FAISSIndex()
        logger.info(f"FAISS index ready: {fi.index.ntotal if fi.index else 0} vectors")
    except Exception as e:
        logger.warning(f"FAISS index not loaded: {e}")

    try:
        from app.models.lda_model import LDAModel
        lda = LDAModel()
        logger.info(f"LDA model ready: {lda.num_topics} topics")
    except Exception as e:
        logger.warning(f"LDA model not loaded: {e}")

    logger.info("ML Engine startup complete.")
    yield
    logger.info("Shutting down ML Engine...")
    from app.database.mongodb import close_connection
    close_connection()


app = FastAPI(
    title="NewsTailor ML Engine",
    description="Personalized News Recommender with Hybrid Recommendations and Bias Mitigation",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(recommend_router)
app.include_router(feedback_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)
