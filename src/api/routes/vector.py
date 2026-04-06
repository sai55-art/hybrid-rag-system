"""
向量接口路由
处理向量数据的插入和检索
"""
from fastapi import APIRouter, HTTPException
from typing import List
import uuid
from src.api.schemas.models import (
    VectorInsertRequest, VectorInsertResponse,
    VectorSearchRequest, VectorSearchResponse, SourceItem
)
from src.vectorstore.milvus_store import get_milvus_store
from src.embeddings.embedder import get_embedder

router = APIRouter(prefix="/api", tags=["vector"])


@router.post("/vector/insert", response_model=VectorInsertResponse)
async def insert_vectors(request: VectorInsertRequest):
    """
    向量插入接口

    将文本向量化后存入Milvus
    """
    try:
        milvus = get_milvus_store()
        embedder = get_embedder()

        # 生成文档ID（如果未提供）
        doc_ids = request.doc_ids
        if doc_ids is None:
            doc_ids = [str(uuid.uuid4()) for _ in request.texts]

        # 确保列表长度一致
        titles = request.titles or [""] * len(request.texts)
        sources = request.sources or ["user_upload"] * len(request.texts)

        # 向量化
        vectors = embedder.embed_texts(request.texts)

        # 插入Milvus
        ids = milvus.insert(
            vectors=vectors,
            doc_ids=doc_ids,
            contents=request.texts,
            titles=titles,
            sources=sources
        )

        return VectorInsertResponse(
            ids=ids,
            count=len(ids),
            status="success"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"插入失败: {str(e)}")


@router.post("/vector/search", response_model=VectorSearchResponse)
async def search_vectors(request: VectorSearchRequest):
    """
    向量检索接口

    根据查询文本检索相似文档
    """
    try:
        milvus = get_milvus_store()
        embedder = get_embedder()

        # 向量化查询
        query_vector = embedder.embed_query(request.query)

        # 检索
        results = milvus.search(query_vector, request.top_k)

        # 格式化结果
        formatted_results = []
        for r in results:
            formatted_results.append(SourceItem(
                content=r.get("content", ""),
                title=r.get("title", ""),
                source=r.get("source", ""),
                score=float(r.get("distance", 0)),
                type="vector"
            ))

        return VectorSearchResponse(
            results=formatted_results,
            query=request.query,
            count=len(formatted_results)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@router.delete("/vector/{doc_id}")
async def delete_vector(doc_id: str):
    """
    删除向量接口

    根据文档ID删除向量数据
    """
    try:
        milvus = get_milvus_store()
        milvus.delete_by_doc_id(doc_id)
        return {"status": "success", "message": f"已删除文档: {doc_id}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.get("/vector/stats")
async def get_vector_stats():
    """
    获取向量库统计信息
    """
    try:
        milvus = get_milvus_store()
        stats = milvus.get_collection_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")