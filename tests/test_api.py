"""
API接口测试脚本
测试各核心接口功能
"""
import httpx
import json
import sys
import os

# API基础URL
API_BASE = "http://localhost:8000/api"


def test_health():
    """测试健康检查"""
    print("\n[测试] 健康检查...")
    try:
        response = httpx.get("http://localhost:8000/health", timeout=10.0)
        if response.status_code == 200:
            print("  ✅ 服务正常")
            return True
        else:
            print(f"  ❌ 服务异常: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 连接失败: {e}")
        return False


def test_chat():
    """测试聊天接口"""
    print("\n[测试] 聊天接口...")
    try:
        response = httpx.post(
            f"{API_BASE}/chat",
            json={"query": "什么是机器学习？", "top_k": 3},
            timeout=60.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 聊天接口正常")
            print(f"  回答: {result.get('answer', '')[:100]}...")
            print(f"  意图: {result.get('intent', '')}")
            print(f"  来源数量: {len(result.get('sources', []))}")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def test_vector_search():
    """测试向量检索接口"""
    print("\n[测试] 向量检索接口...")
    try:
        response = httpx.post(
            f"{API_BASE}/vector/search",
            json={"query": "深度学习", "top_k": 3},
            timeout=30.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 向量检索正常")
            print(f"  结果数量: {result.get('count', 0)}")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def test_vector_insert():
    """测试向量插入接口"""
    print("\n[测试] 向量插入接口...")
    try:
        response = httpx.post(
            f"{API_BASE}/vector/insert",
            json={
                "texts": ["这是一条测试文档内容。"],
                "titles": ["测试文档"],
                "sources": ["测试"]
            },
            timeout=30.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 向量插入正常")
            print(f"  插入ID: {result.get('ids', [])}")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def test_graph():
    """测试图谱接口"""
    print("\n[测试] 图谱数据接口...")
    try:
        response = httpx.get(
            f"{API_BASE}/graph",
            params={"limit": 20},
            timeout=30.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 图谱数据接口正常")
            print(f"  节点数量: {result.get('node_count', 0)}")
            print(f"  边数量: {result.get('edge_count', 0)}")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def test_graph_search():
    """测试图谱检索接口"""
    print("\n[测试] 图谱检索接口...")
    try:
        response = httpx.post(
            f"{API_BASE}/graph/search",
            json={"query": "机器学习", "depth": 2},
            timeout=30.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 图谱检索正常")
            print(f"  找到节点: {len(result.get('nodes', []))}")
            print(f"  找到边: {len(result.get('edges', []))}")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def test_entity_create():
    """测试实体创建接口"""
    print("\n[测试] 实体创建接口...")
    try:
        response = httpx.post(
            f"{API_BASE}/graph/entity",
            json={"name": "测试实体", "entity_type": "Concept"},
            timeout=10.0
        )
        if response.status_code == 200:
            result = response.json()
            print("  ✅ 实体创建正常")
            return True
        else:
            print(f"  ❌ 请求失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("   API接口测试")
    print("=" * 60)

    results = {
        "健康检查": test_health(),
        "聊天接口": test_chat(),
        "向量检索": test_vector_search(),
        "向量插入": test_vector_insert(),
        "图谱数据": test_graph(),
        "图谱检索": test_graph_search(),
        "实体创建": test_entity_create()
    }

    print("\n" + "=" * 60)
    print("   测试结果汇总")
    print("=" * 60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {name}: {status}")

    print(f"\n总计: {passed}/{total} 通过")

    if passed == total:
        print("\n🎉 所有测试通过！")
    else:
        print("\n⚠️ 部分测试失败，请检查服务状态")


if __name__ == "__main__":
    run_all_tests()