"""ExportSaathi AI — FastAPI Application Entrypoint."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routers import (
    approvals,
    assistant,
    costing,
    dashboard,
    documents,
    enquiries,
    health,
    packaging,
    production,
    risk,
    uploads,
)
from app.seed import seed_demo_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="ExportSaathi AI API",
    description="Your First Export. Your Trusted AI Trade Partner. Multi-agent export assistance backend.",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple sliding-window rate limiter per client IP
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def basic_rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        client_ip = request.client.host if request.client else "local"
        now = time.monotonic()
        bucket = _rate_buckets[client_ip]
        while bucket and now - bucket[0] > 60.0:
            bucket.popleft()
        if len(bucket) >= settings.rate_limit_per_minute:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please wait a moment."})
        bucket.append(now)
    return await call_next(request)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "tagline": "Your First Export. Your Trusted AI Trade Partner.",
        "docs": "/docs",
        "health": "/api/health",
    }


app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(enquiries.router)
app.include_router(costing.router)
app.include_router(risk.router)
app.include_router(documents.router)
app.include_router(production.router)
app.include_router(packaging.router)
app.include_router(assistant.router)
app.include_router(approvals.router)
app.include_router(uploads.router)
