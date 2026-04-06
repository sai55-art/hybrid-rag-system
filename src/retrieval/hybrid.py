"""
混合检索引擎模块
融合向量检索和图谱检索结果，实现多路召回
"""
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from config import settings
from src.vectorstore.milvus_store import MilvusStore, get_milvus_store
from src.graphstore.neo4j_store import Neo4jStore, get_neo4j_store
from src.embeddings.embedder import TextEmbedder, get_embedder
from src.retrieval.intent import IntentClassifier, IntentType, get_intent_classifier
from src.llm.alibaba_client import AlibabaLLMClient, get_llm_client


class HybridRetriever:
    """混合检索引擎"""

    def __init__(
        self,
        milvus_store: Optional[MilvusStore] = None,
        neo4j_store: Optional[Neo4jStore] = None,
        embedder: Optional[TextEmbedder] = None,
        classifier: Optional[IntentClassifier] = None,
        llm_client: Optional[AlibabaLLMClient] = None
    ):
        """
        初始化混合检索引擎

        Args:
            milvus_store: Milvus向量库实例
            neo4j_store: Neo4j图数据库实例
            embedder: 向量化实例
            classifier: 意图分类器实例
            llm_client: LLM客户端实例
        """
        self.milvus = milvus_store or get_milvus_store()
        self.neo4j = neo4j_store or get_neo4j_store()
        self.embedder = embedder or get_embedder()
        self.classifier = classifier or get_intent_classifier()
        self.llm = llm_client or get_llm_client()

        print("[HybridRetriever] 混合检索引擎初始化完成")

    def retrieve(
        self,
        query: str,
        top_k: int = None,
        intent: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        执行混合检索

        Args:
            query: 用户查询
            top_k: 检索数量
            intent: 指定意图类型（可选，自动检测）

        Returns:
            检索结果，包含向量结果、图谱结果、融合结果
        """
        top_k = top_k or settings.default_top_k

        # 意图分类
        if intent is None:
            intent_type = self.classifier.classify(query)
            intent = intent_type.value

        # 获取检索策略
        strategy = self.classifier.get_retrieval_strategy(query)

        print(f"[HybridRetriever] 查询意图: {intent}, 策略: {strategy['reason']}")

        # 1. 向量检索
        vector_results = self._vector_search(query, top_k)

        # 2. 图谱检索
        graph_results = self._graph_search(query, strategy["use_graph_depth"])

        # 3. 结果融合
        merged_results = self._merge_results(
            vector_results,
            graph_results,
            strategy["vector_weight"],
            strategy["graph_weight"],
            top_k
        )

        return {
            "query": query,
            "intent": intent,
            "strategy": strategy,
            "vector_results": vector_results,
            "graph_results": graph_results,
            "merged_results": merged_results
        }

    def _vector_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        向量检索

        Args:
            query: 查询文本
            top_k: 检索数量

        Returns:
            向量检索结果
        """
        print(f"[HybridRetriever] 执行向量检索...")
        query_vector = self.embedder.embed_query(query)
        results = self.milvus.search(query_vector, top_k)

        # 格式化结果
        formatted = []
        for r in results:
            formatted.append({
                "content": r.get("content", ""),
                "title": r.get("title", ""),
                "source": r.get("source", ""),
                "score": float(r.get("distance", 0)),
                "type": "vector"
            })

        print(f"[HybridRetriever] 向量检索返回 {len(formatted)} 条结果")
        return formatted

    def _graph_search(self, query: str, depth: int) -> Dict[str, Any]:
        """
        图谱检索

        Args:
            query: 查询文本
            depth: 搜索深度

        Returns:
            图谱检索结果
        """
        print(f"[HybridRetriever] 执行图谱检索...")

        # 提取关键词
        try:
            keywords = self.llm.extract_keywords(query)
        except:
            # 简单关键词提取
            keywords = [word for word in query.split() if len(word) > 2][:5]

        print(f"[HybridRetriever] 关键词: {keywords}")

        # 在图谱中搜索
        graph_data = {"nodes": [], "edges": [], "entities": []}

        for keyword in keywords[:3]:  # 只取前3个关键词
            try:
                result = self.neo4j.search_by_entity(keyword, depth=depth)
                graph_data["nodes"].extend(result.get("nodes", []))
                graph_data["edges"].extend(result.get("edges", []))

                # 提取实体信息
                entities = self.neo4j.query_entities_by_keywords([keyword])
                graph_data["entities"].extend(entities)
            except Exception as e:
                print(f"[HybridRetriever] 图谱搜索 '{keyword}' 失败: {e}")

        # 去重
        graph_data["nodes"] = self._deduplicate_nodes(graph_data["nodes"])
        graph_data["edges"] = self._deduplicate_edges(graph_data["edges"])
        graph_data["entities"] = self._deduplicate_entities(graph_data["entities"])

        # 生成图谱上下文文本
        context_text = self._generate_graph_context(graph_data)

        print(f"[HybridRetriever] 图谱检索返回 {len(graph_data['nodes'])} 个节点, {len(graph_data['edges'])} 条边")

        return {
            "nodes": graph_data["nodes"],
            "edges": graph_data["edges"],
            "entities": graph_data["entities"],
            "context_text": context_text
        }

    def _merge_results(
        self,
        vector_results: List[Dict],
        graph_results: Dict,
        vector_weight: float,
        graph_weight: float,
        top_k: int
    ) -> List[Dict[str, Any]]:
        """
        融合向量检索和图谱检索结果

        Args:
            vector_results: 向量检索结果
            graph_results: 图谱检索结果
            vector_weight: 向量权重
            graph_weight: 图谱权重
            top_k: 最终返回数量

        Returns:
            融合后的结果列表
        """
        merged = []

        # 1. 处理向量结果
        for item in vector_results:
            score = item.get("score", 0) * vector_weight
            merged.append({
                "content": item.get("content", ""),
                "title": item.get("title", ""),
                "source": item.get("source", ""),
                "score": score,
                "type": "vector",
                "weight": vector_weight
            })

        # 2. 处理图谱实体结果
        for entity in graph_results.get("entities", []):
            # 实体的相关性分数（简化处理）
            entity_text = f"{entity.get('name', '')}: {entity.get('type', '')}"
            score = 0.5 * graph_weight  # 基础分数
            merged.append({
                "content": entity_text,
                "title": entity.get("name", ""),
                "source": "知识图谱",
                "score": score,
                "type": "graph",
                "entity_type": entity.get("type", ""),
                "weight": graph_weight
            })

        # 3. 按分数排序
        merged.sort(key=lambda x: x.get("score", 0), reverse=True)

        # 4. 截取top_k
        merged = merged[:top_k]

        return merged

    def _generate_graph_context(self, graph_data: Dict) -> str:
        """
        从图谱数据生成上下文文本

        Args:
            graph_data: 图谱数据

        Returns:
            上下文文本
        """
        context_parts = []

        # 实体信息
        for entity in graph_data.get("entities", [])[:10]:
            name = entity.get("name", "")
            type_ = entity.get("type", "")
            context_parts.append(f"- {name}（{type_}）")

        # 关系信息
        for edge in graph_data.get("edges", [])[:10]:
            # 需要找到节点名称
            from_label = edge.get("from", "")
            to_label = edge.get("to", "")
            rel_label = edge.get("label", "")

            # 查找节点名称
            for node in graph_data.get("nodes", []):
                if node.get("id") == edge.get("from"):
                    from_label = node.get("label", from_label)
                if node.get("id") == edge.get("to"):
                    to_label = node.get("label", to_label)

            if from_label and to_label and rel_label:
                context_parts.append(f"- {from_label} -> {rel_label} -> {to_label}")

        if context_parts:
            return "知识图谱相关信息：\n" + "\n".join(context_parts)
        return ""

    def _deduplicate_nodes(self, nodes: List[Dict]) -> List[Dict]:
        """节点去重"""
        seen = set()
        unique = []
        for node in nodes:
            node_id = node.get("id", "")
            if node_id not in seen:
                seen.add(node_id)
                unique.append(node)
        return unique

    def _deduplicate_edges(self, edges: List[Dict]) -> List[Dict]:
        """边去重"""
        seen = set()
        unique = []
        for edge in edges:
            edge_key = f"{edge.get('from')}-{edge.get('to')}-{edge.get('label')}"
            if edge_key not in seen:
                seen.add(edge_key)
                unique.append(edge)
        return unique

    def _deduplicate_entities(self, entities: List[Dict]) -> List[Dict]:
        """实体去重"""
        seen = set()
        unique = []
        for entity in entities:
            name = entity.get("name", "")
            if name not in seen:
                seen.add(name)
                unique.append(entity)
        return unique

    def build_context_for_llm(self, retrieval_result: Dict) -> str:
        """
        构建LLM上下文

        Args:
            retrieval_result: 检索结果

        Returns:
            构建的上下文文本
        """
        context_parts = []

        # 向量检索结果
        vector_results = retrieval_result.get("vector_results", [])
        if vector_results:
            context_parts.append("=== 相关文档片段 ===")
            for i, item in enumerate(vector_results[:5], 1):
                context_parts.append(f"{i}. {item.get('content', '')[:500]}")

        # 图谱检索结果
        graph_results = retrieval_result.get("graph_results", {})
        graph_context = graph_results.get("context_text", "")
        if graph_context:
            context_parts.append("\n=== 知识图谱信息 ===")
            context_parts.append(graph_context)

        return "\n".join(context_parts)


# 创建全局实例（延迟加载）
_retriever_instance: Optional[HybridRetriever] = None


def get_hybrid_retriever() -> HybridRetriever:
    """获取全局混合检索实例"""
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = HybridRetriever()
    return _retriever_instance