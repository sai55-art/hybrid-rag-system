"""
聊天接口路由
处理用户问答请求，整合检索和LLM生成
"""
from fastapi import APIRouter, HTTPException
from src.api.schemas.models import (
    ChatRequest, ChatResponse, SourceItem
)
from src.retrieval.hybrid import get_hybrid_retriever
from src.llm.alibaba_client import get_llm_client
from config import settings

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    智能问答接口

    流程：
    1. 意图识别
    2. 混合检索（向量 + 图谱）
    3. 构建上下文
    4. LLM生成回答
    """
    try:
        # 获取检索引擎
        retriever = get_hybrid_retriever()

        # 执行混合检索
        retrieval_result = retriever.retrieve(
            query=request.query,
            top_k=request.top_k,
            intent=request.intent
        )

        # 构建LLM上下文
        context = retriever.build_context_for_llm(retrieval_result)

        # 获取LLM客户端
        llm = get_llm_client()

        # 生成回答
        if context:
            answer = llm.chat_with_context(
                query=request.query,
                context=context
            )
        else:
            # 无上下文时直接回答
            answer = llm.generate(request.query)

        # 构建来源列表
        sources = []
        for item in retrieval_result.get("merged_results", []):
            sources.append(SourceItem(
                content=item.get("content", ""),
                title=item.get("title", ""),
                source=item.get("source", ""),
                score=item.get("score", 0.0),
                type=item.get("type", "vector")
            ))

        # 图谱上下文
        graph_context = None
        graph_results = retrieval_result.get("graph_results", {})
        if graph_results.get("nodes") or graph_results.get("edges"):
            graph_context = {
                "nodes": graph_results.get("nodes", []),
                "edges": graph_results.get("edges", []),
                "entities": graph_results.get("entities", [])
            }

        return ChatResponse(
            answer=answer,
            query=request.query,
            intent=retrieval_result.get("intent", "hybrid"),
            sources=sources,
            graph_context=graph_context
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@router.post("/chat/simple")
async def simple_chat(query: str):
    """
    简单聊天接口（GET参数形式）

    Args:
        query: 查询文本

    Returns:
        回答文本
    """
    try:
        llm = get_llm_client()
        answer = llm.generate(query)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")