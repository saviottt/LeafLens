"""PlantCare AI — FastAPI application entry point."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import CORS_ORIGINS, CORS_ORIGIN_REGEX, UPLOAD_DIR
from app.database import init_db
from app.routes import analysis, reports, auth, chatbot

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="PlantCare AI",
    description="AI-powered plant disease detection API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=CORS_ORIGIN_REGEX,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount uploaded images
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# Include routers
app.include_router(auth.router)
app.include_router(analysis.router)
app.include_router(reports.router)
app.include_router(chatbot.router)


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "PlantCare AI"}
