"""
初始化Milvus向量库
创建集合和索引
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vectorstore.milvus_store import MilvusStore
from config import settings


def init_milvus():
    """初始化Milvus向量库"""
    print("=" * 50)
    print("初始化 Milvus 向量库")
    print("=" * 50)

    try:
        # 创建连接
        store = MilvusStore()

        # 创建集合
        store.create_collection(
            description="知识图谱增强RAG系统文档向量集合"
        )

        # 获取统计信息
        stats = store.get_collection_stats()
        print(f"\n集合信息：")
        print(f"  名称: {stats['name']}")
        print(f"  向量维度: {stats['dimension']}")
        print(f"  当前数据量: {stats['row_count']}")

        print("\n[OK] Milvus初始化成功！")
        return True

    except Exception as e:
        print(f"\n[ERROR] Milvus初始化失败: {e}")
        return False


if __name__ == "__main__":
    init_milvus()