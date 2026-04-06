"""
向量化模块
使用阿里云 DashScope API 进行文本向量化 (OpenAI兼容格式)
"""
from typing import List, Optional
import numpy as np
from openai import OpenAI
from config import settings


class TextEmbedder:
    """文本向量化类，通过阿里云API调用向量化模型"""

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        dimension: Optional[int] = None
    ):
        """
        初始化向量化模型

        Args:
            model: 阿里云向量化模型名称，默认 text-embedding-v3
            api_key: 阿里云API Key
            base_url: 阿里云API地址
            dimension: 向量维度，默认 1024
        """
        self.model = model or getattr(settings, 'alibaba_embed_model', 'text-embedding-v3')
        self.api_key = api_key or getattr(settings, 'alibaba_api_key', '')
        self.base_url = base_url or getattr(settings, 'alibaba_base_url', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        self.dimension = dimension or getattr(settings, 'embedding_dim', 1024)

        # 初始化OpenAI客户端（兼容阿里云API）
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

        print(f"[Embedder] 使用阿里云模型: {self.model}")
        print(f"[Embedder] API地址: {self.base_url}")
        print(f"[Embedder] 向量维度: {self.dimension}")

    def _get_embeddings(self, texts: List[str], text_type: str = "document") -> List[List[float]]:
        """
        调用阿里云API获取文本向量

        Args:
            texts: 输入文本列表
            text_type: 文本类型 ('query' 或 'document')

        Returns:
            向量列表
        """
        try:
            # 阿里云API支持批量处理
            response = self.client.embeddings.create(
                model=self.model,
                input=texts,
                dimensions=self.dimension,
                encoding_format="float"
            )

            embeddings = [item.embedding for item in response.data]
            return embeddings

        except Exception as e:
            print(f"[Embedder] 获取向量失败: {e}")
            # 返回零向量作为fallback
            return [[0.0] * self.dimension] * len(texts)

    def embed_texts(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """
        对多个文本进行向量化

        Args:
            texts: 文本列表
            show_progress: 是否显示进度

        Returns:
            向量数组，shape为 (len(texts), dimension)
        """
        if not texts:
            return np.array([])

        print(f"[Embedder] 正在向量化 {len(texts)} 条文本...")

        # 阿里云API支持批量处理，直接批量调用
        batch_size = 20  # 每批最多20条
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            embeddings = self._get_embeddings(batch_texts, text_type="document")
            all_embeddings.extend(embeddings)

            if show_progress:
                processed = min(i + batch_size, len(texts))
                print(f"[Embedder] 已处理 {processed}/{len(texts)} 条")

        print(f"[Embedder] 向量化完成")
        return np.array(all_embeddings)

    def embed_query(self, query: str) -> np.ndarray:
        """
        对单个查询进行向量化

        Args:
            query: 查询文本

        Returns:
            查询向量，shape为 (dimension,)
        """
        if not query:
            return np.zeros(self.dimension)

        embeddings = self._get_embeddings([query], text_type="query")
        return np.array(embeddings[0])

    def embed_batch(
        self,
        texts: List[str],
        batch_size: int = 20,
        show_progress: bool = True
    ) -> np.ndarray:
        """
        批量向量化

        Args:
            texts: 文本列表
            batch_size: 每批数量
            show_progress: 是否显示进度条

        Returns:
            向量数组
        """
        return self.embed_texts(texts, show_progress)

    def get_dimension(self) -> int:
        """获取向量维度"""
        return self.dimension

    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "model_name": self.model,
            "dimension": self.dimension,
            "base_url": self.base_url,
            "provider": "Alibaba Cloud DashScope"
        }


# 创建全局实例（延迟加载）
_embedder_instance: Optional[TextEmbedder] = None


def get_embedder() -> TextEmbedder:
    """获取全局向量化实例（单例模式）"""
    global _embedder_instance
    if _embedder_instance is None:
        _embedder_instance = TextEmbedder()
    return _embedder_instance