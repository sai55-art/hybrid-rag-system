"""
图谱接口路由
处理知识图谱的查询和可视化数据
"""
from fastapi import APIRouter, HTTPException
from src.api.schemas.models import (
    GraphSearchRequest, GraphSearchResponse,
    GraphEntityRequest, GraphRelationRequest,
    GraphDataResponse, GraphNode, GraphEdge
)
from src.graphstore.neo4j_store import get_neo4j_store

router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/graph", response_model=GraphDataResponse)
async def get_graph(limit: int = 100):
    """
    获取完整图谱数据（用于可视化）
    """
    try:
        neo4j = get_neo4j_store()
        graph_data = neo4j.get_graph_data(limit)

        # 格式化节点
        nodes = []
        for n in graph_data.get("nodes", []):
            nodes.append(GraphNode(
                id=n.get("id", ""),
                label=n.get("label", ""),
                group=n.get("group", "Concept"),
                properties=n.get("properties")
            ))

        # 格式化边
        edges = []
        for e in graph_data.get("edges", []):
            edges.append(GraphEdge(
                from_id=e.get("from", ""),
                to_id=e.get("to", ""),
                label=e.get("label", ""),
                properties=e.get("properties")
            ))

        return GraphDataResponse(
            nodes=nodes,
            edges=edges,
            node_count=len(nodes),
            edge_count=len(edges)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取图谱失败: {str(e)}")


@router.post("/graph/search", response_model=GraphSearchResponse)
async def search_graph(request: GraphSearchRequest):
    """
    图谱检索接口

    根据实体名称或关键词搜索相关图谱
    """
    try:
        neo4j = get_neo4j_store()

        result = neo4j.search_by_entity(
            entity_name=request.query,
            depth=request.depth
        )

        # 格式化节点
        nodes = []
        for n in result.get("nodes", []):
            nodes.append(GraphNode(
                id=n.get("id", ""),
                label=n.get("label", ""),
                group=n.get("group", "Concept"),
                properties=n.get("properties")
            ))

        # 格式化边
        edges = []
        for e in result.get("edges", []):
            edges.append(GraphEdge(
                from_id=e.get("from", ""),
                to_id=e.get("to", ""),
                label=e.get("label", ""),
                properties=e.get("properties")
            ))

        # 获取实体信息
        entities = neo4j.query_entities_by_keywords([request.query])

        # 生成上下文文本
        context_text = _generate_context_text(nodes, edges, entities)

        return GraphSearchResponse(
            query=request.query,
            nodes=nodes,
            edges=edges,
            entities=entities,
            context_text=context_text
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@router.post("/graph/entity")
async def create_entity(request: GraphEntityRequest):
    """
    创建实体节点
    """
    try:
        neo4j = get_neo4j_store()
        result = neo4j.create_entity(
            name=request.name,
            entity_type=request.entity_type,
            properties=request.properties
        )
        return {"status": "success", "entity": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建实体失败: {str(e)}")


@router.post("/graph/relation")
async def create_relation(request: GraphRelationRequest):
    """
    创建实体关系
    """
    try:
        neo4j = get_neo4j_store()
        success = neo4j.create_relation(
            from_entity=request.from_entity,
            to_entity=request.to_entity,
            relation_type=request.relation_type,
            from_type=request.from_type,
            to_type=request.to_type
        )
        return {"status": "success" if success else "failed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建关系失败: {str(e)}")


@router.get("/graph/stats")
async def get_graph_stats():
    """
    获取图谱统计信息
    """
    try:
        neo4j = get_neo4j_store()
        stats = neo4j.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计失败: {str(e)}")


@router.delete("/graph/clear")
async def clear_graph():
    """
    清空图谱数据（谨慎使用）
    """
    try:
        neo4j = get_neo4j_store()
        neo4j.clear_all()
        return {"status": "success", "message": "图谱已清空"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清空失败: {str(e)}")


def _generate_context_text(nodes, edges, entities) -> str:
    """生成图谱上下文文本"""
    parts = []

    # 实体信息
    for entity in entities[:10]:
        name = entity.get("name", "")
        type_ = entity.get("type", "")
        parts.append(f"- {name}（{type_}）")

    # 关系信息
    for edge in edges[:10]:
        from_label = ""
        to_label = ""
        for node in nodes:
            if node.id == edge.from_id:
                from_label = node.label
            if node.id == edge.to_id:
                to_label = node.label

        if from_label and to_label:
            parts.append(f"- {from_label} → {edge.label} → {to_label}")

    if parts:
        return "知识图谱相关信息：\n" + "\n".join(parts)
    return ""