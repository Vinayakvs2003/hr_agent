from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from db.base import init_db
from api.candidates import router as candidates_router
from api.roles import router as roles_router
from api.screening import router as screening_router
from api.dashboard import router as dashboard_router
from api.websockets import router as ws_router
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="HR Recruitment Agent API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidates_router, prefix="/api")
app.include_router(roles_router, prefix="/api")
app.include_router(screening_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
