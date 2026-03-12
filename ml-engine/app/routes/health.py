from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "NewsTailor ML Engine",
        "version": "1.0.0",
    }
