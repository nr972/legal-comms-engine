from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import settings
from api.database import Base, engine
from api.models import communication as _communication_model  # noqa: F401 — registers ORM model
from api.routers import claude, communications, logs, templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables if they don't exist (development convenience)
    Base.metadata.create_all(bind=engine)
    # Ensure output directories exist
    settings.generated_dir.mkdir(parents=True, exist_ok=True)
    settings.templates_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Generate common legal communications from templates with intelligent variable insertion.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["*"],
)


app.include_router(templates.router)
app.include_router(communications.router)
app.include_router(logs.router)
app.include_router(claude.router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
