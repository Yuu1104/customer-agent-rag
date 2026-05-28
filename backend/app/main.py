from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.batch import router as batch_router
from app.api.bm25_retrieve import router as bm25_router
from app.api.hybrid_retrieve import router as hybrid_router
from app.api.health import router as health_router
from app.api.retrieve import router as retrieve_router
from app.api.chat import router as chat_router  # Day6 新增：导入 chat 路由
from app.api.route import router as route_router  # Day8 新增
from app.api.decompose import router as decompose_router
app = FastAPI(
    title="Customer Agent RAG API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册已有接口
app.include_router(health_router)
app.include_router(retrieve_router)

# Day6 新增：注册 /api/chat
app.include_router(chat_router)
app.include_router(route_router)  # Day8 新增：注册 /api/route
app.include_router(decompose_router)
app.include_router(bm25_router)
app.include_router(hybrid_router)
app.include_router(batch_router)

IMAGE_DIR = Path(__file__).resolve().parents[2] / "data" / "raw" / "KownledgeBase" / "插图"

if IMAGE_DIR.exists():
    app.mount("/manual_images", StaticFiles(directory=str(IMAGE_DIR)), name="manual_images")
