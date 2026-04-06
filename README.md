# 知识图谱增强混合检索RAG智能问答系统

## 项目简介

这是一个结合**向量检索**和**知识图谱**的混合RAG（检索增强生成）智能问答系统。系统能够：
- 自动识别用户查询意图（推理问题/检索问题）
- 进行多路召回（向量检索 + 图谱检索）
- 生成准确的答案并提供来源追溯
- 可视化展示知识图谱

## 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 后端框架 | FastAPI | 高性能异步API |
| 向量数据库 | Milvus | 向量存储与检索 |
| 图数据库 | Neo4j | 知识图谱存储 |
| 大模型 | 阿里云 qwen-plus | 云端LLM调用 |
| 前端 | Gradio | Web界面 |
| 向量模型 | bge-large-zh-v1.5 | 中文向量模型 |

## 项目结构

```
RAG_plus/
├── config/                 # 配置管理
├── data/                   # 数据目录
├── src/                    # 核心源码
│   ├── embeddings/         # 向量化模块
│   ├── vectorstore/        # Milvus操作
│   ├── graphstore/         # Neo4j操作
│   ├── retrieval/          # 检索引擎（意图识别+混合检索）
│   ├── llm/                # LLM调用
│   └── api/                # FastAPI接口
├── frontend/               # Gradio前端
├── scripts/                # 初始化脚本
├── docker/                 # Docker配置
├── tests/                  # 测试文件
├── requirements.txt        # 依赖清单
├── .env                    # 环境配置
└── README.md               # 说明文档
```

## 快速开始

### 1. 环境准备

```bash
# 激活conda环境
conda activate lang_graph

# 安装依赖
pip install -r requirements.txt
```

### 2. 启动服务

**启动 Milvus（Docker）：**
```bash
cd docker
docker-compose up -d
```

**确认 Neo4j 已运行：**
- 您已有的 Neo4j Docker 服务需要正常运行

### 3. 初始化数据

```bash
# 初始化Milvus
python scripts/init_milvus.py

# 初始化Neo4j
python scripts/init_neo4j.py

# 导入示例数据（百科知识）
python scripts/load_data.py
```

### 4. 启动应用

```bash
# 启动后端API
uvicorn src.api.main:app --reload --port 8000

# 启动前端界面（另开终端）
python frontend/gradio_app.py
```

### 5. 访问系统

- **API文档**: http://localhost:8000/docs
- **前端界面**: http://localhost:7860

## API接口

### 智能问答
```bash
POST /api/chat
{
    "query": "什么是机器学习？",
    "top_k": 5
}
```

### 向量检索
```bash
POST /api/vector/search
{
    "query": "深度学习",
    "top_k": 5
}
```

### 图谱检索
```bash
POST /api/graph/search
{
    "query": "机器学习",
    "depth": 2
}
```

### 获取图谱数据
```bash
GET /api/graph?limit=100
```

## 功能特性

### 1. 意图识别
系统自动分析用户查询，判断意图类型：
- **推理问题**：侧重图谱检索，获取关系信息
- **检索问题**：侧重向量检索，获取具体事实
- **混合问题**：平衡检索策略

### 2. 混合检索
- 向量检索：使用 bge-large-zh-v1.5 模型进行语义相似度匹配
- 图谱检索：从 Neo4j 查询实体及其关系网络
- 结果融合：加权融合两种检索结果

### 3. 图谱可视化
- 使用 pyvis 生成交互式图谱
- 支持节点拖拽、缩放
- 点击节点查看详情

## 配置说明

修改 `.env` 文件配置：

```ini
# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# 阿里云API
ALIBABA_API_KEY=your_api_key
ALIBABA_MODEL=qwen-plus

# 检索参数
DEFAULT_TOP_K=5
VECTOR_WEIGHT=0.6
GRAPH_WEIGHT=0.4
```

## 测试

```bash
# 运行API测试
python tests/test_api.py
```

## 部署到服务器

### Docker部署（推荐）

```bash
# 构建镜像
docker build -t rag-system .

# 运行容器
docker run -d -p 8000:8000 -p 7860:7860 rag-system
```

### 手动部署

1. 安装 Python 3.10+
2. 安装 Docker（用于 Milvus/Neo4j）
3. 按上述步骤配置运行

## 项目亮点

- ✅ 混合检索策略（向量 + 图谱）
- ✅ 智能意图识别
- ✅ 图谱可视化展示
- ✅ 来源可追溯
- ✅ 完整 API 文档
- ✅ 适合面试演示

## 许可证

MIT License