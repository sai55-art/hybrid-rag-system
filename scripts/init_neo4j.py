"""
初始化Neo4j图数据库
创建约束和索引，导入基础数据
"""
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graphstore.neo4j_store import Neo4jStore
from config import settings


def init_neo4j():
    """初始化Neo4j图数据库"""
    print("=" * 50)
    print("初始化 Neo4j 图数据库")
    print("=" * 50)

    try:
        # 创建连接
        store = Neo4jStore()

        # 创建约束（确保实体名称唯一）
        print("\n创建约束...")
        try:
            store.execute_cypher("""
                CREATE CONSTRAINT entity_name_unique IF NOT EXISTS
                FOR (n:Concept) REQUIRE n.name IS UNIQUE
            """)
        except Exception as e:
            print(f"  约束可能已存在: {e}")

        # 创建索引
        print("创建索引...")
        try:
            store.execute_cypher("""
                CREATE INDEX entity_name_index IF NOT EXISTS
                FOR (n:Concept) ON (n.name)
            """)
        except Exception as e:
            print(f"  索引可能已存在: {e}")

        # 获取统计信息
        stats = store.get_stats()
        print(f"\n当前图谱统计：")
        print(f"  节点数量: {stats['node_count']}")
        print(f"  边数量: {stats['edge_count']}")

        print("\n[OK] Neo4j初始化成功！")
        return True

    except Exception as e:
        print(f"\n[ERROR] Neo4j初始化失败: {e}")
        return False


if __name__ == "__main__":
    init_neo4j()