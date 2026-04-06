"""
FastAPI数据模型定义
使用Pydantic定义请求和响应模型
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# ============== 请求模型 ==============

class ChatRequest(BaseModel):
    """聊天请求"""
    query: str = Field(..., description="用户查询内容", min_length=1)
    top_k: Optional[int] = Field(default=5, description="检索数量", ge=1, le=20)
    intent: Optional[str] = Field(default=None, description="指定意图类型")


class VectorInsertRequest(BaseModel):
    """向量插入请求"""
    texts: List[str] = Field(..., description="文本列表", min_items=1)
    doc_ids: Optional[List[str]] = Field(default=None, description="文档ID列表")
    titles: Optional[List[str]] = Field(default=None, description="标题列表")
    sources: Optional[List[str]] = Field(default=None, description="来源列表")


class VectorSearchRequest(BaseModel):
    """向量检索请求"""
    query: str = Field(..., description="查询文本", min_length=1)
    top_k: Optional[int] = Field(default=5, description="检索数量", ge=1, le=20)


class GraphSearchRequest(BaseModel):
    """图谱检索请求"""
    query: str = Field(..., description="查询文本或实体名称", min_length=1)
    depth: Optional[int] = Field(default=2, description="搜索深度", ge=1, le=5)


class GraphEntityRequest(BaseModel):
    """实体创建请求"""
    name: str = Field(..., description="实体名称")
    entity_type: str = Field(default="Concept", description="实体类型")
    properties: Optional[Dict[str, Any]] = Field(default=None, description="实体属性")


class GraphRelationRequest(BaseModel):
    """关系创建请求"""
    from_entity: str = Field(..., description="源实体名称")
    to_entity: str = Field(..., description="目标实体名称")
    relation_type: str = Field(..., description="关系类型")
    from_type: Optional[str] = Field(default="Concept", description="源实体类型")
    to_type: Optional[str] = Field(default="Concept", description="目标实体类型")


# ============== 响应模型 ==============

class SourceItem(BaseModel):
    """来源项"""
    content: str = Field(..., description="内容")
    title: Optional[str] = Field(default="", description="标题")
    source: Optional[str] = Field(default="", description="来源")
    score: float = Field(default=0.0, description="相关性分数")
    type: str = Field(default="vector", description="来源类型")


class ChatResponse(BaseModel):
    """聊天响应"""
    answer: str = Field(..., description="生成的回答")
    query: str = Field(..., description="原始查询")
    intent: str = Field(..., description="意图类型")
    sources: List[SourceItem] = Field(default_factory=list, description="来源列表")
    graph_context: Optional[Dict[str, Any]] = Field(default=None, description="图谱上下文")


class VectorInsertResponse(BaseModel):
    """向量插入响应"""
    ids: List[int] = Field(..., description="插入的主键ID列表")
    count: int = Field(..., description="插入数量")
    status: str = Field(default="success", description="状态")


class VectorSearchResponse(BaseModel):
    """向量检索响应"""
    results: List[SourceItem] = Field(..., description="检索结果")
    query: str = Field(..., description="查询文本")
    count: int = Field(..., description="结果数量")


class GraphNode(BaseModel):
    """图谱节点"""
    id: str = Field(..., description="节点ID")
    label: str = Field(..., description="节点标签（名称）")
    group: str = Field(default="Concept", description="节点分组（类型）")
    properties: Optional[Dict[str, Any]] = Field(default=None, description="节点属性")


class GraphEdge(BaseModel):
    """图谱边"""
    from_id: str = Field(..., description="源节点ID", alias="from")
    to_id: str = Field(..., description="目标节点ID", alias="to")
    label: str = Field(..., description="边标签（关系类型）")
    properties: Optional[Dict[str, Any]] = Field(default=None, description="边属性")

    class Config:
        populate_by_name = True


class GraphDataResponse(BaseModel):
    """图谱数据响应"""
    nodes: List[GraphNode] = Field(default_factory=list, description="节点列表")
    edges: List[GraphEdge] = Field(default_factory=list, description="边列表")
    node_count: int = Field(default=0, description="节点数量")
    edge_count: int = Field(default=0, description="边数量")


class GraphSearchResponse(BaseModel):
    """图谱检索响应"""
    query: str = Field(..., description="查询文本")
    nodes: List[GraphNode] = Field(default_factory=list, description="节点列表")
    edges: List[GraphEdge] = Field(default_factory=list, description="边列表")
    entities: List[Dict[str, Any]] = Field(default_factory=list, description="实体列表")
    context_text: Optional[str] = Field(default=None, description="上下文文本")


class StatusResponse(BaseModel):
    """状态响应"""
    status: str = Field(default="ok", description="状态")
    message: Optional[str] = Field(default=None, description="消息")


class StatsResponse(BaseModel):
    """统计响应"""
    milvus: Dict[str, Any] = Field(default_factory=dict, description="Milvus统计")
    neo4j: Dict[str, Any] = Field(default_factory=dict, description="Neo4j统计")
    embedder: Dict[str, Any] = Field(default_factory=dict, description="向量化统计")