from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "TRUSTLENS AI",
        "message": "Backend is working properly"
    }