"""
配置管理模块
使用 pydantic-settings 管理所有配置项，支持 .env 文件和环境变量
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """系统配置类，所有配置项从环境变量或.env文件读取"""

    # Milvus 向量数据库配置
    milvus_host: str = Field(default="localhost", description="Milvus服务地址")
    milvus_port: int = Field(default=19530, description="Milvus服务端口")

    # Neo4j 图数据库配置
    neo4j_uri: str = Field(default="bolt://localhost:7687", description="Neo4j连接URI")
    neo4j_user: str = Field(default="neo4j", description="Neo4j用户名")
    neo4j_password: str = Field(default="ms828160", description="Neo4j密码")

    # 阿里云LLM API配置
    alibaba_api_key: str = Field(
        default="sk-5e95f1beef5c4b16b526b775a04221fb",
        description="阿里云API Key"
    )
    alibaba_base_url: str = Field(
        default="https://dashscope.aliyuncs.com/compatible-mode/v1",
        description="阿里云API基础URL"
    )
    alibaba_model: str = Field(default="qwen-plus", description="阿里云模型名称")

    # 阿里云向量化模型配置（与LLM共用API Key）
    alibaba_embed_model: str = Field(
        default="text-embedding-v3",
        description="阿里云向量化模型名称"
    )
    embedding_dim: int = Field(default=1024, description="向量维度(text-embedding-v3)")

    # Milvus集合配置
    collection_name: str = Field(
        default="rag_documents",
        description="Milvus集合名称"
    )

    # 检索配置
    default_top_k: int = Field(default=5, description="默认检索数量")
    vector_weight: float = Field(default=0.6, description="向量检索权重")
    graph_weight: float = Field(default=0.4, description="图谱检索权重")

    # 服务配置
    api_host: str = Field(default="0.0.0.0", description="API服务地址")
    api_port: int = Field(default=8000, description="API服务端口")
    gradio_port: int = Field(default=7860, description="Gradio服务端口")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()