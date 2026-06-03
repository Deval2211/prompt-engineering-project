from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import chat, conversations, evaluations, examples, prompts, security
from app.core.config import settings
from app.core.logging import configure_logging
from app.db.session import init_db

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Luxury Travel Consultant AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok", "env": settings.app_env}


app.include_router(chat.router, prefix="/api")
app.include_router(prompts.router, prefix="/api")
app.include_router(examples.router, prefix="/api")
app.include_router(evaluations.router, prefix="/api")
app.include_router(security.router, prefix="/api")
app.include_router(conversations.router, prefix="/api")
