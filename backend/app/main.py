from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai.registry import init_providers
from app.config import settings
from app.routers import auth, users, problems, messages, ai, proposals, ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_providers()
    yield


app = FastAPI(
    title="PolyMathAI",
    description="Collaborative mathematics platform for frontier problem solving",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(problems.router)
app.include_router(messages.router)
app.include_router(ai.router)
app.include_router(proposals.router)
app.include_router(ws.router)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "polymathai-api"}
