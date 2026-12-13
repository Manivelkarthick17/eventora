from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.engine import Engine

from app.api.routes.auth import router as auth_router
from app.api.routes.bookings import router as bookings_router
from app.api.routes.events import router as events_router
from app.db.base import Base
from app.db.session import get_engine


def create_app(
    database_engine: Engine | None = None,
) -> FastAPI:

    @asynccontextmanager
    async def lifespan(
        application: FastAPI,
    ) -> AsyncIterator[None]:
        engine = database_engine if database_engine is not None else get_engine()

        Base.metadata.create_all(bind=engine)

        yield

    application = FastAPI(
        title="Eventora API",
        lifespan=lifespan,
    )

    application.include_router(auth_router)
    application.include_router(events_router)
    application.include_router(bookings_router)

    @application.get("/api/health")
    def health_check() -> dict[str, str]:
        return {
            "status": "ok",
            "service": "Eventora",
        }

    return application


app = create_app()
