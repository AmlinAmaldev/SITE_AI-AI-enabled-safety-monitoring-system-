from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.live import router as live_router
from backend.api.video import router as video_router


app = FastAPI(
    title="SITE AI",
    description="AI-powered Industrial Safety Monitoring System",
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ROUTES
# ============================================================

app.include_router(
    live_router,
    prefix="/api/live",
    tags=["Live Observation"]
)

app.include_router(
    video_router,
    prefix="/api/video",
    tags=["Video Observation"]
)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "application": "SITE AI",
        "status": "running",
        "message": "Industrial Safety Monitoring API"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }