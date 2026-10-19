from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import health, me
from app.core.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="CivicConnect AI API",
        version="0.1.0",
        description="REST API for the CivicConnect AI Flutter app, backed by "
        "the existing Supabase Postgres database.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.include_router(health.router)
    app.include_router(me.router)
    return app


app = create_app()
