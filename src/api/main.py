"""
FastAPI应用入口
整合所有路由，提供API服务
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from src.api.schemas.models import StatusResponse, StatsResponse
from src.api.routes import chat, vector, graph
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    print(f"[FastAPI] 服务启动中...")
    print(f"[FastAPI] 地址: http://{settings.api_host}:{settings.api_port}")

    # 预加载组件（可选，首次请求时会自动加载）
    try:
        # 测试连接
        from src.vectorstore.milvus_store import get_milvus_store
        from src.graphstore.neo4j_store import get_neo4j_store
        print("[FastAPI] Milvus连接测试...")
        milvus = get_milvus_store()
        print("[FastAPI] Neo4j连接测试...")
        neo4j = get_neo4j_store()
        print("[FastAPI] 所有组件连接成功")
    except Exception as e:
        print(f"[FastAPI] 组件连接警告: {e}")

    yield

    # 关闭时清理
    print("[FastAPI] 服务关闭中...")


# 创建FastAPI应用
app = FastAPI(
    title="知识图谱增强混合检索RAG系统",
    description="结合向量检索和知识图谱的智能问答系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chat.router)
app.include_router(vector.router)
app.include_router(graph.router)


# 根路径
@app.get("/", response_model=StatusResponse)
async def root():
    """根路径，返回服务状态"""
    return StatusResponse(
        status="ok",
        message="知识图谱增强混合检索RAG系统运行正常"
    )


# 健康检查
@app.get("/health", response_model=StatusResponse)
async def health_check():
    """健康检查接口"""
    return StatusResponse(status="ok")


# 系统状态
@app.get("/api/status", response_model=StatsResponse)
async def get_system_status():
    """获取系统状态"""
    stats = StatsResponse()

    try:
        from src.vectorstore.milvus_store import get_milvus_store
        milvus = get_milvus_store()
        stats.milvus = milvus.get_collection_stats()
    except Exception as e:
        stats.milvus = {"error": str(e)}

    try:
        from src.graphstore.neo4j_store import get_neo4j_store
        neo4j = get_neo4j_store()
        stats.neo4j = neo4j.get_stats()
    except Exception as e:
        stats.neo4j = {"error": str(e)}

    try:
        from src.embeddings.embedder import get_embedder
        embedder = get_embedder()
        stats.embedder = embedder.get_model_info()
    except Exception as e:
        stats.embedder = {"error": str(e)}

    return stats


# 运行入口
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )