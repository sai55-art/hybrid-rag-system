# 知识图谱增强RAG智能问答系统 - 启动指南

## 一、环境准备

### 1. 依赖安装
```bash
pip install -r requirements.txt
```

### 2. 启动基础服务

**Milvus向量数据库：**
```bash
cd docker
docker-compose up -d
```

**Neo4j图数据库：**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/ms828160 \
  neo4j:latest
```

### 3. 配置文件

确保 `.env` 文件配置正确：
```env
# Milvus配置
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Neo4j配置
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=ms828160

# 阿里云API配置（LLM + 向量化共用）
ALIBABA_API_KEY=your_api_key
ALIBABA_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
ALIBABA_MODEL=qwen-plus
ALIBABA_EMBED_MODEL=text-embedding-v3
EMBEDDING_DIM=1024
```

## 二、启动步骤

### 方式一：分别启动（推荐开发调试）

**1. 启动API服务**
```bash
cd D:/study/AgentLearn/RAG_plus
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

**2. 启动前端界面（新终端）**
```bash
cd D:/study/AgentLearn/RAG_plus
python frontend/gradio_app.py
```

### 方式二：一键启动脚本

Windows:
```bash
start.bat
```

Linux/Mac:
```bash
./start.sh
```

## 三、初始化数据

首次运行需要导入示例数据：

```bash
python scripts/init_milvus.py    # 初始化向量库
python scripts/load_data.py       # 导入文档和图谱数据
```

## 四、访问地址

| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost:7860 |
| API服务 | http://localhost:8000 |
| API文档 | http://localhost:8000/docs |
| Milvus | localhost:19530 |
| Neo4j浏览器 | http://localhost:7474 |

## 五、功能说明

- **智能问答**：输入问题，自动进行意图识别和混合检索
- **知识图谱**：可视化浏览实体关系网络，支持拖拽、缩放
- **数据管理**：手动添加文档和图谱数据

## 六、技术栈

| 组件 | 技术 |
|------|------|
| 向量模型 | 阿里云 text-embedding-v3 (1024维) |
| LLM | 阿里云 qwen-plus |
| 向量库 | Milvus |
| 图数据库 | Neo4j |
| 后端框架 | FastAPI |
| 前端框架 | Gradio + vis.js |