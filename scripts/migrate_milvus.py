"""
向量库迁移脚本
删除旧的1024维集合，创建新的768维集合（使用Ollama向量化）
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pymilvus import connections, utility
from config import settings


def migrate_milvus():
    """迁移Milvus向量库"""
    print("=" * 50)
    print("Milvus 向量库迁移")
    print("=" * 50)

    print(f"\n旧配置: 维度 1024 (bge-large-zh-v1.5)")
    print(f"新配置: 维度 768 (nomic-embed-text)")

    try:
        # 连接Milvus
        print(f"\n连接 Milvus: {settings.milvus_host}:{settings.milvus_port}")
        connections.connect(
            alias="default",
            host=settings.milvus_host,
            port=settings.milvus_port
        )
        print("连接成功")

        # 检查旧集合是否存在
        collection_name = settings.collection_name
        if utility.has_collection(collection_name):
            print(f"\n集合 '{collection_name}' 存在，正在删除...")
            utility.drop_collection(collection_name)
            print(f"旧集合已删除")
        else:
            print(f"\n集合 '{collection_name}' 不存在，无需删除")

        # 断开连接
        connections.disconnect("default")
        print("\n连接已关闭")

        print("\n" + "=" * 50)
        print("[OK] 迁移准备完成！")
        print("=" * 50)
        print("\n请运行以下命令重新导入数据:")
        print("  python scripts/load_data.py")

        return True

    except Exception as e:
        print(f"\n[ERROR] 迁移失败: {e}")
        return False


if __name__ == "__main__":
    migrate_milvus()