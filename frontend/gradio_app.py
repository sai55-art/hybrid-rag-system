"""
Gradio前端界面 - 简约美观风格
提供问答界面和知识图谱可视化
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
import httpx
import json
import base64
from typing import List, Dict, Any
from config import settings


API_BASE = f"http://localhost:{settings.api_port}/api"


# ==================== 样式HTML ====================
def get_styles() -> str:
    """返回CSS样式 - 直接覆盖Gradio默认样式"""
    return '''
<style>
/* 强制覆盖Gradio默认样式 */
* { box-sizing: border-box; }

/* 主容器 - 浅灰背景 */
body, .gradio-container, main, [class*="container"] {
    background: #f0f4f8 !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

/* 所有卡片/分组 */
.gr-group, [class*="group"], [class*="card"], section {
    background: white !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
    padding: 16px !important;
    margin: 12px 0 !important;
}

/* 标题 */
h1, .main-title h1 {
    color: #111827 !important;
    font-size: 24px !important;
    font-weight: 700 !important;
    text-align: center !important;
    margin-bottom: 8px !important;
}

p, .main-title p {
    color: #6b7280 !important;
    font-size: 14px !important;
    text-align: center !important;
}

/* 输入框 */
input[type="text"], textarea, .gr-text-input, [class*="textbox"] input, [class*="textbox"] textarea {
    background: white !important;
    border: 2px solid #d1d5db !important;
    border-radius: 6px !important;
    color: #111827 !important;
    font-size: 14px !important;
    padding: 10px 12px !important;
}

input:focus, textarea:focus, .gr-text-input:focus {
    border-color: #2563eb !important;
    outline: 2px solid rgba(37, 99, 235, 0.3) !important;
}

/* 按钮 */
button, .gr-button, [class*="button"] {
    border-radius: 6px !important;
    font-weight: 500 !important;
    padding: 10px 20px !important;
}

button.primary, .gr-button-primary, [variant="primary"] {
    background: #2563eb !important;
    color: white !important;
    border: none !important;
}

button.secondary, .gr-button-secondary {
    background: white !important;
    color: #374151 !important;
    border: 1px solid #d1d5db !important;
}

button:hover {
    opacity: 0.9 !important;
}

/* 标签 */
label, .gr-label, [class*="label"] {
    color: #374151 !important;
    font-weight: 600 !important;
    font-size: 14px !important;
}

/* 滑块 */
input[type="range"], .gr-slider, [class*="slider"] input {
    background: #e5e7eb !important;
    height: 4px !important;
}

/* 标签页 */
.tabs, [class*="tabs"], nav-tabs {
    border-bottom: 1px solid #e5e7eb !important;
}

.tab, [class*="tab"], button.tab {
    background: white !important;
    color: #6b7280 !important;
    padding: 8px 16px !important;
    border: 1px solid #e5e7eb !important;
    border-bottom: none !important;
    border-radius: 4px 4px 0 0 !important;
}

.tab.active, [class*="tab-selected"], button.selected {
    color: #2563eb !important;
    border-bottom: 2px solid #2563eb !important;
}

/* 下拉框 */
select, .gr-dropdown, [class*="dropdown"] select {
    background: white !important;
    border: 2px solid #d1d5db !important;
    border-radius: 6px !important;
    color: #111827 !important;
    padding: 8px 12px !important;
}

/* 响应式 */
@media (max-width: 768px) {
    h1 { font-size: 18px; }
    .gr-group { padding: 12px; }
}

/* 自定义类 */
.tech-tag {
    display: inline-block;
    background: #e5e7eb;
    color: #374151;
    padding: 4px 12px;
    border-radius: 4px;
    font-size: 12px;
    margin: 4px;
}

.status-bar {
    display: flex;
    justify-content: center;
    gap: 16px;
    padding: 12px;
    background: white;
    border-radius: 8px;
    margin-bottom: 16px;
    flex-wrap: wrap;
}

.status-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: #4b5563;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
}

.status-dot.green { background: #22c55e; }
.status-dot.red { background: #ef4444; }

.answer-box {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    padding: 16px;
    color: #111827;
}

.source-item {
    background: #f9fafb;
    border-left: 3px solid #2563eb;
    padding: 10px 12px;
    margin: 8px 0;
    border-radius: 0 4px 4px 0;
}

.source-tag {
    background: #2563eb;
    color: white;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 11px;
}

.empty-hint {
    text-align: center;
    color: #9ca3af;
    padding: 24px;
    background: #f9fafb;
    border-radius: 6px;
}

.error-msg {
    text-align: center;
    color: #dc2626;
    padding: 16px;
    background: #fef2f2;
    border-radius: 6px;
}

.success-msg {
    text-align: center;
    color: #16a34a;
    padding: 12px;
    background: #f0fdf4;
    border-radius: 6px;
}

.footer {
    text-align: center;
    color: #6b7280;
    font-size: 12px;
    padding: 12px;
    border-top: 1px solid #e5e7eb;
    margin-top: 16px;
}
</style>
'''


# ==================== API函数 ====================

def get_system_status() -> Dict[str, Any]:
    try:
        response = httpx.get(f"{API_BASE}/status", timeout=5.0)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return {"milvus": {"row_count": 0}, "neo4j": {"node_count": 0, "edge_count": 0}}


def chat_with_rag(query: str, top_k: int) -> tuple:
    if not query.strip():
        return empty_hint("请输入问题"), empty_hint("等待查询"), empty_hint("等待查询")
    try:
        response = httpx.post(f"{API_BASE}/chat", json={"query": query, "top_k": top_k}, timeout=60.0)
        result = response.json()
        answer = result.get("answer", "无法生成回答")
        sources = result.get("sources", [])
        graph = result.get("graph_context", {})
        return format_answer(answer), format_sources(sources), generate_graph(graph)
    except httpx.TimeoutException:
        return error_msg("请求超时"), "", ""
    except Exception as e:
        return error_msg(f"错误: {str(e)}"), "", ""


def empty_hint(text: str) -> str:
    return f'<div class="empty-hint">{text}</div>'


def error_msg(text: str) -> str:
    return f'<div class="error-msg">{text}</div>'


def success_msg(text: str) -> str:
    return f'<div class="success-msg">{text}</div>'


def format_answer(answer: str) -> str:
    return f'<div class="answer-box"><b style="color:#2563eb;">AI回答</b><p style="color:#111827;margin-top:8px;line-height:1.6;">{answer}</p></div>'


def format_sources(sources: List[Dict]) -> str:
    if not sources:
        return empty_hint("暂无来源")
    html = ""
    for src in sources:
        tag = "图谱" if src.get("type") == "graph" else "向量"
        html += f'''<div class="source-item">
            <span class="source-tag">{tag}</span> {src.get("title", "未知")}
            <div style="color:#6b7280;font-size:12px;margin-top:4px;">相关度: {src.get("score", 0):.1%}</div>
            <div style="color:#4b5563;font-size:13px;margin-top:6px;">{src.get("content", "")[:150]}...</div>
        </div>'''
    return html


def generate_graph(graph: Dict, height: int = 400) -> str:
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    if not nodes and not edges:
        return empty_hint("暂无图谱")

    vis_nodes = []
    seen = set()
    for n in nodes:
        label = n.get("label", n.get("id", ""))
        if label in seen: continue
        seen.add(label)
        colors = {"Concept": "#22c55e", "Person": "#ef4444", "Technology": "#2563eb", "Organization": "#f59e0b"}
        vis_nodes.append({"id": label, "label": label, "color": colors.get(n.get("group"), "#8b5cf6"), "font": {"color": "#111827"}})

    vis_edges = []
    seen_e = set()
    for e in edges:
        f = e.get("from_id", e.get("from", ""))
        t = e.get("to_id", e.get("to", ""))
        l = e.get("label", "")
        key = f"{f}|{t}|{l}"
        if key in seen_e: continue
        seen_e.add(key)
        vis_edges.append({"from": f, "to": t, "label": l, "color": "#9ca3af"})

    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<script src="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.2/dist/vis-network.min.js"></script>
<style>body{{margin:0;background:#f9fafb}}#g{{width:100%;height:{height}px}}</style></head>
<body><div id="g"></div><script>
new vis.Network(document.getElementById("g"),{
nodes:new vis.DataSet({json.dumps(vis_nodes)}),
edges:new vis.DataSet({json.dumps(vis_edges)})
},{nodes:{font:{color:"#111827"}},edges:{font:{color:"#6b7280"}}});
</script></body></html>'''

    encoded = base64.b64encode(html.encode()).decode()
    return f'<iframe src="data:text/html;base64,{encoded}" style="width:100%;height:{height}px;border:none;"></iframe>'


def get_full_graph(limit: int = 100) -> str:
    try:
        r = httpx.get(f"{API_BASE}/graph", params={"limit": limit}, timeout=30.0)
        return generate_graph({"nodes": r.json().get("nodes", []), "edges": r.json().get("edges", [])}, 500)
    except Exception as e:
        return error_msg(f"获取失败: {e}")


def search_graph(query: str, depth: int) -> str:
    if not query.strip():
        return empty_hint("请输入关键词")
    try:
        r = httpx.post(f"{API_BASE}/graph/search", json={"query": query, "depth": depth}, timeout=30.0)
        data = r.json()
        if not data.get("nodes"):
            return empty_hint("未找到实体")
        return generate_graph({"nodes": data.get("nodes", []), "edges": data.get("edges", [])}, 500)
    except Exception as e:
        return error_msg(f"搜索失败: {e}")


def insert_doc(text: str, title: str, source: str) -> str:
    if not text.strip():
        return error_msg("请输入内容")
    try:
        r = httpx.post(f"{API_BASE}/vector/insert", json={"texts": [text], "titles": [title] if title else None, "sources": [source] if source else None}, timeout=30.0)
        return success_msg(f"成功! ID: {r.json().get('ids', [])}")
    except Exception as e:
        return error_msg(f"失败: {e}")


def create_entity(name: str, type: str) -> str:
    if not name.strip():
        return error_msg("请输入名称")
    try:
        r = httpx.post(f"{API_BASE}/graph/entity", json={"name": name, "entity_type": type}, timeout=10.0)
        return success_msg(f"成功: {name} ({type})")
    except Exception as e:
        return error_msg(f"失败: {e}")


def create_relation(f: str, t: str, r: str) -> str:
    if not all([f, t, r]):
        return error_msg("请填写完整")
    try:
        httpx.post(f"{API_BASE}/graph/relation", json={"from_entity": f, "to_entity": t, "relation_type": r}, timeout=10.0)
        return success_msg(f"成功: {f} -> {r} -> {t}")
    except Exception as e:
        return error_msg(f"失败: {e}")


# ==================== 界面 ====================

def create_interface():
    status = get_system_status()
    mc = status.get("milvus", {}).get("row_count", 0)
    nc = status.get("neo4j", {}).get("node_count", 0)
    ec = status.get("neo4j", {}).get("edge_count", 0)

    ms = "green" if mc >= 0 else "red"
    ns = "green" if nc >= 0 else "red"

    with gr.Blocks(title="知识图谱增强RAG系统") as demo:
        gr.HTML(get_styles())

        gr.HTML(f'''
<div style="text-align:center;padding:24px 16px;margin-bottom:16px;">
    <h1 style="color:#111827;font-size:22px;font-weight:700;margin:0 0 8px;">知识图谱增强混合检索 RAG 智能问答系统</h1>
    <p style="color:#6b7280;font-size:14px;margin:0;">向量检索 + 知识图谱多路召回</p>
    <div style="margin-top:12px;">
        <span class="tech-tag">FastAPI</span>
        <span class="tech-tag">Milvus</span>
        <span class="tech-tag">Neo4j</span>
        <span class="tech-tag">阿里云LLM</span>
    </div>
</div>
''')

        gr.HTML(f'''
<div class="status-bar">
    <div class="status-item"><span class="status-dot {ms}"></span> Milvus</div>
    <div class="status-item"><span class="status-dot {ns}"></span> Neo4j</div>
    <div class="status-item"><span class="status-dot green"></span> LLM</div>
    <div class="status-item" style="color:#2563eb;">向量: {mc}</div>
    <div class="status-item" style="color:#22c55e;">节点: {nc}</div>
    <div class="status-item" style="color:#8b5cf6;">边: {ec}</div>
</div>
''')

        with gr.Tabs():
            with gr.TabItem("智能问答"):
                with gr.Row():
                    with gr.Column(scale=2):
                        query = gr.Textbox(placeholder="输入问题，如：什么是机器学习？", lines=3, label="问题")
                        top_k = gr.Slider(1, 10, value=5, step=1, label="检索数量")
                        ask_btn = gr.Button("开始问答", variant="primary")
                    with gr.Column(scale=3):
                        answer = gr.HTML(value=empty_hint("输入问题后点击开始问答"))

                with gr.Row():
                    sources = gr.HTML(value=empty_hint("来源信息"))

                with gr.Row():
                    graph = gr.HTML(value=empty_hint("知识图谱"))

                ask_btn.click(chat_with_rag, [query, top_k], [answer, sources, graph])

            with gr.TabItem("知识图谱"):
                with gr.Row():
                    limit = gr.Slider(10, 200, value=50, step=10, label="节点限制")
                    load_btn = gr.Button("加载图谱", variant="primary")

                with gr.Row():
                    search = gr.Textbox(placeholder="搜索实体", label="关键词")
                    depth = gr.Slider(1, 5, value=2, step=1, label="深度")
                    search_btn = gr.Button("搜索")

                full_graph = gr.HTML(value=empty_hint("点击加载图谱"))

                load_btn.click(get_full_graph, [limit], [full_graph])
                search_btn.click(search_graph, [search, depth], [full_graph])

            with gr.TabItem("数据管理"):
                with gr.Row():
                    with gr.Column():
                        doc_text = gr.Textbox(lines=4, placeholder="文档内容", label="内容")
                        doc_title = gr.Textbox(label="标题")
                        doc_source = gr.Textbox(label="来源")
                        insert_btn = gr.Button("插入文档")
                        insert_res = gr.HTML()

                    with gr.Column():
                        entity_name = gr.Textbox(label="实体名称")
                        entity_type = gr.Dropdown(["Concept", "Person", "Organization", "Technology", "Event"], value="Concept", label="类型")
                        entity_btn = gr.Button("创建实体")
                        entity_res = gr.HTML()

                        from_e = gr.Textbox(label="源实体")
                        to_e = gr.Textbox(label="目标实体")
                        rel_type = gr.Textbox(label="关系")
                        rel_btn = gr.Button("创建关系")
                        rel_res = gr.HTML()

                insert_btn.click(insert_doc, [doc_text, doc_title, doc_source], [insert_res])
                entity_btn.click(create_entity, [entity_name, entity_type], [entity_res])
                rel_btn.click(create_relation, [from_e, to_e, rel_type], [rel_res])

        gr.HTML('<div class="footer">知识图谱增强RAG系统 | FastAPI + Milvus + Neo4j + 阿里云LLM</div>')

    return demo


if __name__ == "__main__":
    create_interface().launch(server_name="0.0.0.0", server_port=settings.gradio_port, share=False, show_error=True)