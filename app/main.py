from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import ensure_directories, settings
from app.db.database import Base, engine
from app.routes import ingest, library, pages, rag, search


def create_app() -> FastAPI:
    ensure_directories()
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title=settings.app_name)

    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    app.mount("/media", StaticFiles(directory="data"), name="media")

    app.include_router(pages.router)
    app.include_router(ingest.router)
    app.include_router(search.router)
    app.include_router(rag.router)
    app.include_router(library.router)

    return app


app = create_app()