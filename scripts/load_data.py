"""
数据导入脚本
导入百科知识领域的示例文档和知识图谱数据
"""
import sys
import os
import json
import csv

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.vectorstore.milvus_store import get_milvus_store
from src.graphstore.neo4j_store import get_neo4j_store
from src.embeddings.embedder import get_embedder
from config import settings


# 百科知识示例文档数据
DOCUMENTS = [
    {
        "title": "机器学习概述",
        "content": """机器学习是人工智能的一个分支，它使计算机系统能够从数据中学习并改进，而无需进行明确的编程。
机器学习的主要类型包括监督学习、无监督学习和强化学习。监督学习使用标记数据来训练模型，
无监督学习从未标记数据中发现模式，强化学习通过与环境交互来学习最优策略。
常见的机器学习算法包括线性回归、决策树、支持向量机、神经网络等。
机器学习广泛应用于图像识别、自然语言处理、推荐系统、医疗诊断等领域。""",
        "source": "百科知识库"
    },
    {
        "title": "深度学习简介",
        "content": """深度学习是机器学习的一个子领域，它使用多层神经网络来学习数据的表示。
深度神经网络可以自动提取特征，无需人工特征工程。常见的深度学习架构包括卷积神经网络(CNN)、
循环神经网络(RNN)、长短期记忆网络(LSTM)、Transformer等。
深度学习在计算机视觉、语音识别、自然语言处理等领域取得了突破性进展。
代表性的深度学习框架有TensorFlow、PyTorch、Keras等。
深度学习的发展推动了人工智能在图像生成、自动驾驶、智能对话等领域的应用。""",
        "source": "百科知识库"
    },
    {
        "title": "自然语言处理",
        "content": """自然语言处理(NLP)是人工智能的一个重要领域，研究计算机如何理解、解释和生成人类语言。
NLP的主要任务包括文本分类、情感分析、机器翻译、问答系统、文本摘要等。
传统NLP方法使用规则和统计模型，现代NLP主要采用深度学习方法。
重要的NLP技术包括词嵌入(Word Embedding)、注意力机制、预训练语言模型。
代表性模型有BERT、GPT、T5等大型语言模型。
NLP广泛应用于搜索引擎、智能客服、内容推荐、社交媒体分析等场景。""",
        "source": "百科知识库"
    },
    {
        "title": "知识图谱概念",
        "content": """知识图谱是一种结构化的知识表示方式，使用图结构来描述实体及其关系。
知识图谱由节点(实体)和边(关系)组成，能够直观地表示知识的语义关系。
知识图谱的构建包括实体识别、关系抽取、知识融合等步骤。
著名的知识图谱项目有Google Knowledge Graph、Wikipedia、Freebase等。
知识图谱在智能搜索、问答系统、推荐系统等领域有重要应用。
知识图谱与深度学习的结合是当前人工智能研究的热点方向。""",
        "source": "百科知识库"
    },
    {
        "title": "向量数据库",
        "content": """向量数据库是专门用于存储和检索向量数据的数据库系统。
向量数据库支持高效的相似度搜索，可以快速找到与查询向量最相似的数据。
常见的向量数据库有Milvus、Pinecone、Weaviate、Chroma等。
向量数据库广泛应用于语义搜索、推荐系统、图像检索、RAG系统等场景。
向量数据库的核心技术包括向量索引(HNSW、IVF)和相似度度量(余弦、欧氏距离)。
向量数据库与大语言模型的结合推动了RAG技术的发展。""",
        "source": "百科知识库"
    },
    {
        "title": "RAG系统原理",
        "content": """RAG(检索增强生成)是一种结合检索系统和生成模型的AI架构。
RAG系统首先从知识库中检索相关信息，然后将检索结果作为上下文输入到生成模型。
RAG可以减少大模型的幻觉问题，提高回答的准确性和可追溯性。
RAG系统通常包含向量检索、知识图谱检索、多路召回等组件。
RAG在问答系统、文档摘要、代码生成等场景有广泛应用。
RAG技术的发展推动了企业知识库、智能客服等应用的落地。""",
        "source": "百科知识库"
    },
    {
        "title": "人工智能发展历史",
        "content": """人工智能的发展经历了多次浪潮。1950年代，图灵提出图灵测试，奠定了AI的理论基础。
1960-1970年代，符号主义AI兴起，专家系统得到广泛应用。
1980年代，神经网络研究复兴，反向传播算法被广泛应用。
1990-2000年代，机器学习成为主流，支持向量机等算法取得成功。
2010年代，深度学习突破，CNN、RNN等架构在视觉和NLP领域取得突破。
2020年代，大语言模型兴起，GPT、BERT等模型推动AI进入新阶段。
当前AI正在向多模态、具身智能、AGI等方向发展。""",
        "source": "百科知识库"
    },
    {
        "title": "神经网络基础",
        "content": """神经网络是深度学习的基础架构，模拟人脑神经元的工作方式。
神经网络由输入层、隐藏层和输出层组成，通过权重连接各层神经元。
激活函数(Sigmoid、ReLU等)为神经网络引入非线性能力。
训练神经网络使用反向传播算法和梯度下降优化方法。
常见的神经网络结构有全连接网络、卷积网络、循环网络等。
神经网络的发展从浅层网络到深层网络，再到Transformer架构。
现代神经网络在图像、语音、文本等领域都有出色表现。""",
        "source": "百科知识库"
    }
]


# 百科知识图谱实体数据
ENTITIES = [
    {"name": "机器学习", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "深度学习", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "自然语言处理", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "知识图谱", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "向量数据库", "type": "Concept", "properties": {"field": "Data"}},
    {"name": "RAG系统", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "人工智能", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "神经网络", "type": "Concept", "properties": {"field": "AI"}},
    {"name": "监督学习", "type": "Concept", "properties": {"category": "ML"}},
    {"name": "无监督学习", "type": "Concept", "properties": {"category": "ML"}},
    {"name": "强化学习", "type": "Concept", "properties": {"category": "ML"}},
    {"name": "CNN", "type": "Concept", "properties": {"category": "DL"}},
    {"name": "RNN", "type": "Concept", "properties": {"category": "DL"}},
    {"name": "Transformer", "type": "Concept", "properties": {"category": "DL"}},
    {"name": "BERT", "type": "Concept", "properties": {"category": "NLP"}},
    {"name": "GPT", "type": "Concept", "properties": {"category": "NLP"}},
    {"name": "Milvus", "type": "Technology", "properties": {"type": "VectorDB"}},
    {"name": "Neo4j", "type": "Technology", "properties": {"type": "GraphDB"}},
    {"name": "TensorFlow", "type": "Technology", "properties": {"type": "Framework"}},
    {"name": "PyTorch", "type": "Technology", "properties": {"type": "Framework"}},
    {"name": "图灵", "type": "Person", "properties": {"nationality": "UK"}},
    {"name": "Hinton", "type": "Person", "properties": {"nationality": "CA"}},
    {"name": "LeCun", "type": "Person", "properties": {"nationality": "FR/US"}},
]


# 百科知识图谱关系数据
RELATIONS = [
    {"from": "深度学习", "to": "机器学习", "type": "是子领域"},
    {"from": "机器学习", "to": "人工智能", "type": "是分支"},
    {"from": "自然语言处理", "to": "人工智能", "type": "是分支"},
    {"from": "知识图谱", "to": "人工智能", "type": "是应用"},
    {"from": "RAG系统", "to": "知识图谱", "type": "使用"},
    {"from": "RAG系统", "to": "向量数据库", "type": "使用"},
    {"from": "CNN", "to": "深度学习", "type": "是架构"},
    {"from": "RNN", "to": "深度学习", "type": "是架构"},
    {"from": "Transformer", "to": "深度学习", "type": "是架构"},
    {"from": "BERT", "to": "Transformer", "type": "基于"},
    {"from": "GPT", "to": "Transformer", "type": "基于"},
    {"from": "BERT", "to": "自然语言处理", "type": "应用于"},
    {"from": "GPT", "to": "自然语言处理", "type": "应用于"},
    {"from": "监督学习", "to": "机器学习", "type": "是类型"},
    {"from": "无监督学习", "to": "机器学习", "type": "是类型"},
    {"from": "强化学习", "to": "机器学习", "type": "是类型"},
    {"from": "神经网络", "to": "深度学习", "type": "是基础"},
    {"from": "Milvus", "to": "向量数据库", "type": "是实现"},
    {"from": "Neo4j", "to": "知识图谱", "type": "存储"},
    {"from": "TensorFlow", "to": "深度学习", "type": "是框架"},
    {"from": "PyTorch", "to": "深度学习", "type": "是框架"},
    {"from": "图灵", "to": "人工智能", "type": "奠基人"},
    {"from": "Hinton", "to": "深度学习", "type": "推动者"},
    {"from": "LeCun", "to": "CNN", "type": "发明者"},
]


def load_documents():
    """加载文档数据到Milvus"""
    print("=" * 50)
    print("加载文档数据到 Milvus")
    print("=" * 50)

    try:
        milvus = get_milvus_store()
        embedder = get_embedder()

        texts = [doc["content"] for doc in DOCUMENTS]
        titles = [doc["title"] for doc in DOCUMENTS]
        sources = [doc["source"] for doc in DOCUMENTS]
        doc_ids = [f"doc_{i}" for i in range(len(DOCUMENTS))]

        print(f"\n正在向量化 {len(texts)} 条文档...")
        vectors = embedder.embed_texts(texts, show_progress=True)

        print("正在插入 Milvus...")
        ids = milvus.insert(
            vectors=vectors,
            doc_ids=doc_ids,
            contents=texts,
            titles=titles,
            sources=sources
        )

        print(f"\n[OK] 文档数据加载成功！共 {len(ids)} 条")
        return True

    except Exception as e:
        print(f"\n[ERROR] 文档加载失败: {e}")
        return False


def load_knowledge_graph():
    """加载知识图谱数据到Neo4j"""
    print("=" * 50)
    print("加载知识图谱数据到 Neo4j")
    print("=" * 50)

    try:
        neo4j = get_neo4j_store()

        # 创建实体
        print(f"\n正在创建 {len(ENTITIES)} 个实体...")
        for entity in ENTITIES:
            neo4j.create_entity(
                name=entity["name"],
                entity_type=entity["type"],
                properties=entity.get("properties", {})
            )
            print(f"  创建实体: {entity['name']} ({entity['type']})")

        # 创建关系
        print(f"\n正在创建 {len(RELATIONS)} 条关系...")
        for rel in RELATIONS:
            success = neo4j.create_relation(
                from_entity=rel["from"],
                to_entity=rel["to"],
                relation_type=rel["type"]
            )
            if success:
                print(f"  创建关系: {rel['from']} -> {rel['type']} -> {rel['to']}")

        # 获取统计
        stats = neo4j.get_stats()
        print(f"\n图谱统计：")
        print(f"  节点数量: {stats['node_count']}")
        print(f"  边数量: {stats['edge_count']}")

        print(f"\n[OK] 知识图谱加载成功！")
        return True

    except Exception as e:
        print(f"\n[ERROR] 图谱加载失败: {e}")
        return False


def load_all_data():
    """加载所有数据"""
    print("\n" + "=" * 60)
    print("   百科知识数据导入")
    print("=" * 60)

    # 加载文档
    doc_success = load_documents()

    # 加载图谱
    graph_success = load_knowledge_graph()

    # 总结
    print("\n" + "=" * 60)
    print("   数据导入完成")
    print("=" * 60)
    print(f"文档数据: {'成功' if doc_success else '失败'}")
    print(f"图谱数据: {'成功' if graph_success else '失败'}")


if __name__ == "__main__":
    load_all_data()