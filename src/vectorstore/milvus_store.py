"""
Milvus向量数据库操作模块
实现向量集合的创建、插入、检索和删除功能
"""
from typing import List, Dict, Any, Optional
import numpy as np
from pymilvus import (
    connections,
    Collection,
    CollectionSchema,
    FieldSchema,
    DataType,
    utility
)
from config import settings


class MilvusStore:
    """Milvus向量存储操作类"""

    def __init__(
        self,
        collection_name: Optional[str] = None,
        dimension: Optional[int] = None
    ):
        """
        初始化Milvus连接

        Args:
            collection_name: 集合名称，默认使用配置
            dimension: 向量维度，默认使用配置
        """
        self.collection_name = collection_name or settings.collection_name
        self.dimension = dimension or settings.embedding_dim
        self.host = settings.milvus_host
        self.port = settings.milvus_port

        # 连接Milvus
        self._connect()
        self.collection: Optional[Collection] = None

    def _connect(self):
        """连接到Milvus服务器"""
        print(f"[Milvus] 正在连接: {self.host}:{self.port}")
        try:
            connections.connect(
                alias="default",
                host=self.host,
                port=self.port
            )
            print("[Milvus] 连接成功")
        except Exception as e:
            print(f"[Milvus] 连接失败: {e}")
            raise

    def create_collection(self, description: str = "RAG文档向量集合"):
        """
        创建向量集合

        Args:
            description: 集合描述
        """
        # 检查集合是否已存在
        if utility.has_collection(self.collection_name):
            print(f"[Milvus] 集合 '{self.collection_name}' 已存在")
            self.collection = Collection(self.collection_name)
            return

        print(f"[Milvus] 正在创建集合: {self.collection_name}")

        # 定义字段
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="doc_id", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=2048),
            FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=256),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=self.dimension)
        ]

        # 创建schema
        schema = CollectionSchema(
            fields=fields,
            description=description
        )

        # 创建集合
        self.collection = Collection(
            name=self.collection_name,
            schema=schema
        )

        # 创建索引（IVF_FLAT索引，适合中等规模数据）
        index_params = {
            "metric_type": "COSINE",  # 余弦相似度
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }
        self.collection.create_index(
            field_name="embedding",
            index_params=index_params
        )

        print(f"[Milvus] 集合创建完成，索引类型: IVF_FLAT")

    def insert(
        self,
        vectors: np.ndarray,
        doc_ids: List[str],
        contents: List[str],
        titles: Optional[List[str]] = None,
        sources: Optional[List[str]] = None
    ) -> List[int]:
        """
        插入向量数据

        Args:
            vectors: 向量数组，shape为 (n, dimension)
            doc_ids: 文档ID列表
            contents: 文档内容列表
            titles: 文档标题列表
            sources: 文档来源列表

        Returns:
            插入的主键ID列表
        """
        if self.collection is None:
            self.create_collection()

        # 处理默认值
        if titles is None:
            titles = [""] * len(doc_ids)
        if sources is None:
            sources = [""] * len(doc_ids)

        # 准备数据
        data = [
            doc_ids,
            contents,
            titles,
            sources,
            vectors.tolist()
        ]

        print(f"[Milvus] 正在插入 {len(doc_ids)} 条数据...")
        result = self.collection.insert(data)
        self.collection.flush()  # 刷新数据
        print(f"[Milvus] 插入完成")

        return result.primary_keys

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5,
        filter_expr: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        向量检索

        Args:
            query_vector: 查询向量
            top_k: 返回数量
            filter_expr: 过滤表达式

        Returns:
            检索结果列表，包含id、distance、content等信息
        """
        if self.collection is None:
            self.collection = Collection(self.collection_name)

        # 加载集合到内存
        self.collection.load()

        # 搜索参数
        search_params = {
            "metric_type": "COSINE",
            "params": {"nprobe": 16}
        }

        # 执行搜索
        results = self.collection.search(
            data=[query_vector.tolist()],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=filter_expr,
            output_fields=["doc_id", "content", "title", "source"]
        )

        # 解析结果
        search_results = []
        for hits in results:
            for hit in hits:
                result_item = {
                    "id": hit.id,
                    "distance": hit.distance,  # 余弦相似度
                    "doc_id": hit.entity.get("doc_id"),
                    "content": hit.entity.get("content"),
                    "title": hit.entity.get("title"),
                    "source": hit.entity.get("source")
                }
                search_results.append(result_item)

        return search_results

    def delete_by_doc_id(self, doc_id: str):
        """
        根据文档ID删除数据

        Args:
            doc_id: 文档ID
        """
        if self.collection is None:
            self.collection = Collection(self.collection_name)

        expr = f'doc_id == "{doc_id}"'
        self.collection.delete(expr)
        self.collection.flush()
        print(f"[Milvus] 已删除文档: {doc_id}")

    def delete_all(self):
        """删除集合中所有数据"""
        if self.collection is None:
            self.collection = Collection(self.collection_name)

        self.collection.delete("id >= 0")
        self.collection.flush()
        print("[Milvus] 已删除所有数据")

    def get_collection_stats(self) -> Dict[str, Any]:
        """获取集合统计信息"""
        if self.collection is None:
            self.create_collection()

        # 刷新以获取最新统计
        self.collection.flush()
        row_count = self.collection.num_entities
        return {
            "name": self.collection_name,
            "row_count": row_count,
            "dimension": self.dimension
        }

    def drop_collection(self):
        """删除集合"""
        if utility.has_collection(self.collection_name):
            utility.drop_collection(self.collection_name)
            print(f"[Milvus] 集合 '{self.collection_name}' 已删除")
            self.collection = None

    def close(self):
        """关闭连接"""
        connections.disconnect("default")
        print("[Milvus] 连接已关闭")


# 创建全局实例（延迟加载）
_milvus_instance: Optional[MilvusStore] = None


def get_milvus_store() -> MilvusStore:
    """获取全局Milvus实例（单例模式）"""
    global _milvus_instance
    if _milvus_instance is None:
        _milvus_instance = MilvusStore()
    return _milvus_instance