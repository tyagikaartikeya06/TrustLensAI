
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from app.api.router import api_router


app = FastAPI(
    title="TRUSTLENS AI",
    description="AI-powered Digital Trust and Online Safety Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register all API routes
app.include_router(api_router)


@app.get("/")
def home():

    return {
        "message": "Welcome to TRUSTLENS AI",
        "status": "Running"
    }
