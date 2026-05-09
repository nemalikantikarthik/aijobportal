"""
AI Job Apply Portal - FastAPI Backend
Main application entry point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import structlog

from app.core.config import settings
from app.core.database import engine, Base
from app.api.v1.endpoints import auth, users, resumes, jobs, applications, analytics

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("Starting AI Job Portal API", environment=settings.ENVIRONMENT)
    # Initialize DB tables (use alembic migrations in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")
    yield
    logger.info("Shutting down AI Job Portal API")


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered automated job application platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── Middleware ─────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ────────────────────────────────────────────────────────────────

API_PREFIX = "/api/v1"

app.include_router(auth.router,         prefix=f"{API_PREFIX}/auth",         tags=["Authentication"])
app.include_router(users.router,        prefix=f"{API_PREFIX}/users",        tags=["Users"])
app.include_router(resumes.router,      prefix=f"{API_PREFIX}/resumes",      tags=["Resumes"])
app.include_router(jobs.router,         prefix=f"{API_PREFIX}/jobs",         tags=["Jobs"])
app.include_router(applications.router, prefix=f"{API_PREFIX}/applications", tags=["Applications"])
app.include_router(analytics.router,    prefix=f"{API_PREFIX}/analytics",    tags=["Analytics"])


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
