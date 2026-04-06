"""
Gradio前端界面 - 重构版本
模块化设计、主题支持、优化布局
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
import httpx
import json
import base64
from typing import List, Dict, Any, Optional
from pathlib import Path

from config import settings
from frontend.theme import (
    LIGHT_THEME, DARK_THEME, get_css_variables,
    NODE_TYPE_COLORS, ENTITY_TYPES
)


API_BASE = f"http://localhost:{settings.api_port}/api"
CSS_PATH = Path(__file__).parent / "styles.css"


# ==================== 样式加载 ====================

def load_css(theme: str = "light") -> str:
    """加载CSS样式文件并应用主题变量"""
    css_content = CSS_PATH.read_text(encoding="utf-8")
    theme_obj = LIGHT_THEME if theme == "light" else DARK_THEME

    # 直接生成CSS变量定义（不使用<style>标签）
    css_vars = f"""
:root {{
    --color-primary: {theme_obj.primary};
    --color-primary-hover: {theme_obj.primary_hover};
    --color-primary-light: {theme_obj.primary_light};
    --color-success: {theme_obj.success};
    --color-success-bg: {theme_obj.success_bg};
    --color-warning: {theme_obj.warning};
    --color-warning-bg: {theme_obj.warning_bg};
    --color-error: {theme_obj.error};
    --color-error-bg: {theme_obj.error_bg};
    --text-primary: {theme_obj.text_primary};
    --text-secondary: {theme_obj.text_secondary};
    --text-muted: {theme_obj.text_muted};
    --text-inverse: {theme_obj.text_inverse};
    --bg-primary: {theme_obj.bg_primary};
    --bg-secondary: {theme_obj.bg_secondary};
    --bg-tertiary: {theme_obj.bg_tertiary};
    --border-primary: {theme_obj.border_primary};
    --border-secondary: {theme_obj.border_secondary};
    --border-focus: {theme_obj.border_focus};
    --graph-concept: {theme_obj.graph_concept};
    --graph-person: {theme_obj.graph_person};
    --graph-tech: {theme_obj.graph_technology};
    --graph-org: {theme_obj.graph_org};
    --graph-event: {theme_obj.graph_event};
}}
"""
    return css_vars + "\n" + css_content


def get_header_html(title: str, subtitle: str, tech_tags: List[str]) -> str:
    """生成页面头部HTML"""
    tags_html = "".join(
        f'<span class="tech-tag">{tag}</span>' for tag in tech_tags
    )
    return f'''
<div class="header-section">
    <h1>{title}</h1>
    <p>{subtitle}</p>
    <div style="margin-top: 16px;">{tags_html}</div>
</div>
'''


def get_status_bar_html(status_data: Dict) -> str:
    """生成状态栏HTML"""
    mc = status_data.get("milvus", {}).get("row_count", 0)
    nc = status_data.get("neo4j", {}).get("node_count", 0)
    ec = status_data.get("neo4j", {}).get("edge_count", 0)

    milvus_status = "green" if mc >= 0 else "red"
    neo4j_status = "green" if nc >= 0 else "red"

    return f'''
<div class="status-bar">
    <div class="status-item">
        <span class="status-dot {milvus_status}"></span>
        <span>Milvus</span>
    </div>
    <div class="status-item">
        <span class="status-dot {neo4j_status}"></span>
        <span>Neo4j</span>
    </div>
    <div class="status-item">
        <span class="status-dot green"></span>
        <span>LLM</span>
    </div>
    <div class="status-item status-count">向量: {mc}</div>
    <div class="status-item status-count" style="color: var(--color-success);">节点: {nc}</div>
    <div class="status-item status-count" style="color: var(--graph-event);">边: {ec}</div>
</div>
'''


# ==================== HTML组件生成 ====================

def empty_hint(text: str) -> str:
    """空状态提示"""
    return f'<div class="empty-hint">{text}</div>'


def error_msg(text: str) -> str:
    """错误消息"""
    return f'<div class="error-msg">{text}</div>'


def success_msg(text: str) -> str:
    """成功消息"""
    return f'<div class="success-msg">{text}</div>'


def format_answer(answer: str) -> str:
    """格式化回答内容"""
    return f'''
<div class="answer-box">
    <div class="answer-header">AI 回答</div>
    <div class="answer-content">{answer}</div>
</div>
'''


def format_sources(sources: List[Dict]) -> str:
    """格式化来源信息"""
    if not sources:
        return empty_hint("暂无来源信息")

    html_parts = []
    for src in sources:
        tag = "图谱" if src.get("type") == "graph" else "向量"
        score = src.get("score", 0)
        title = src.get("title", "未知来源")
        content = src.get("content", "")
        content_preview = content[:200] if len(content) > 200 else content

        html_parts.append(f'''
<div class="source-item">
    <span class="source-tag">{tag}</span>
    <span class="source-title">{title}</span>
    <div class="source-meta">相关度: {score:.1%}</div>
    <div class="source-content">{content_preview}...</div>
</div>
''')

    return "".join(html_parts)


def generate_graph_html(
    nodes: List[Dict],
    edges: List[Dict],
    height: int = 450
) -> str:
    """生成知识图谱可视化HTML"""
    if not nodes and not edges:
        return empty_hint("暂无图谱数据")

    # 处理节点
    vis_nodes = []
    seen_nodes = set()

    for n in nodes:
        label = n.get("label", n.get("id", n.get("name", "")))
        if label in seen_nodes:
            continue
        seen_nodes.add(label)

        node_type = n.get("group", n.get("type", "Concept"))
        color = NODE_TYPE_COLORS.get(node_type, "var(--graph-concept)")

        vis_nodes.append({
            "id": label,
            "label": label,
            "color": color,
            "font": {"color": "var(--text-primary)", "size": 14},
            "size": 25,
            "shape": "dot"
        })

    # 处理边
    vis_edges = []
    seen_edges = set()

    for e in edges:
        from_id = e.get("from_id", e.get("from", e.get("source", "")))
        to_id = e.get("to_id", e.get("to", e.get("target", "")))
        rel_label = e.get("label", e.get("relation", ""))

        edge_key = f"{from_id}|{to_id}|{rel_label}"
        if edge_key in seen_edges:
            continue
        seen_edges.add(edge_key)

        vis_edges.append({
            "from": from_id,
            "to": to_id,
            "label": rel_label,
            "color": {"color": "var(--border-primary)", "inherit": False},
            "font": {"color": "var(--text-secondary)", "size": 12},
            "arrows": "to"
        })

    # 生成嵌入HTML
    graph_html = f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/vis-network/9.1.2/dist/vis-network.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 0;
            background: var(--bg-tertiary);
            font-family: sans-serif;
        }}
        #graph-container {{
            width: 100%;
            height: {height}px;
            border: none;
        }}
    </style>
</head>
<body>
    <div id="graph-container"></div>
    <script>
        var nodes = new vis.DataSet({json.dumps(vis_nodes)});
        var edges = new vis.DataSet({json.dumps(vis_edges)});
        var container = document.getElementById('graph-container');
        var data = {{nodes: nodes, edges: edges}};
        var options = {{
            nodes: {{
                shape: 'dot',
                size: 25,
                font: {{
                    color: '#111827',
                    size: 14,
                    face: 'sans-serif'
                }},
                borderWidth: 2,
                shadow: true
            }},
            edges: {{
                color: {{
                    color: '#9ca3af',
                    inherit: false
                }},
                font: {{
                    color: '#6b7280',
                    size: 12,
                    align: 'middle'
                }},
                arrows: {{
                    to: {{enabled: true, scaleFactor: 0.8}}
                }},
                smooth: {{
                    type: 'curvedCW',
                    roundness: 0.2
                }},
                width: 2
            }},
            physics: {{
                barnesHut: {{
                    gravitationalConstant: -3000,
                    centralGravity: 0.3,
                    springLength: 100,
                    springConstant: 0.05,
                    damping: 0.15,
                    avoidOverlap: 0.5
                }},
                stabilization: {{
                    iterations: 200,
                    fit: true
                }},
                enabled: true
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 100,
                zoomView: true,
                dragView: true,
                dragNodes: true
            }}
        }};
        var network = new vis.Network(container, data, options);
        network.on("stabilizationIterationsDone", function() {{
            network.fit();
        }});
    </script>
</body>
</html>'''

    encoded = base64.b64encode(graph_html.encode("utf-8")).decode("utf-8")
    return f'''
<div class="graph-container">
    <iframe src="data:text/html;base64,{encoded}" style="width:100%;height:{height}px;border:none;"></iframe>
</div>
'''


# ==================== API调用函数 ====================

def get_system_status() -> Dict[str, Any]:
    """获取系统状态"""
    try:
        response = httpx.get(f"{API_BASE}/status", timeout=5.0)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return {
        "milvus": {"row_count": 0},
        "neo4j": {"node_count": 0, "edge_count": 0}
    }


def chat_with_rag(query: str, top_k: int) -> tuple:
    """RAG问答"""
    if not query.strip():
        return (
            empty_hint("请输入问题开始问答"),
            empty_hint("等待查询"),
            empty_hint("等待查询")
        )

    try:
        response = httpx.post(
            f"{API_BASE}/chat",
            json={"query": query, "top_k": top_k},
            timeout=60.0
        )
        result = response.json()

        answer = result.get("answer", "无法生成回答")
        sources = result.get("sources", [])
        graph_data = result.get("graph_context", {})

        return (
            format_answer(answer),
            format_sources(sources),
            generate_graph_html(
                graph_data.get("nodes", []),
                graph_data.get("edges", [])
            )
        )
    except httpx.TimeoutException:
        return error_msg("请求超时，请稍后重试"), "", ""
    except Exception as e:
        return error_msg(f"请求失败: {str(e)}"), "", ""


def get_full_graph(limit: int = 100) -> str:
    """获取完整知识图谱"""
    try:
        response = httpx.get(
            f"{API_BASE}/graph",
            params={"limit": limit},
            timeout=30.0
        )
        data = response.json()
        return generate_graph_html(
            data.get("nodes", []),
            data.get("edges", []),
            height=500
        )
    except Exception as e:
        return error_msg(f"获取图谱失败: {str(e)}")


def search_graph(query: str, depth: int) -> str:
    """搜索知识图谱"""
    if not query.strip():
        return empty_hint("请输入关键词搜索")

    try:
        response = httpx.post(
            f"{API_BASE}/graph/search",
            json={"query": query, "depth": depth},
            timeout=30.0
        )
        data = response.json()

        if not data.get("nodes"):
            return empty_hint("未找到相关实体")

        return generate_graph_html(
            data.get("nodes", []),
            data.get("edges", []),
            height=500
        )
    except Exception as e:
        return error_msg(f"搜索失败: {str(e)}")


def insert_document(text: str, title: str, source: str) -> str:
    """插入文档"""
    if not text.strip():
        return error_msg("请输入文档内容")

    try:
        response = httpx.post(
            f"{API_BASE}/vector/insert",
            json={
                "texts": [text],
                "titles": [title] if title else None,
                "sources": [source] if source else None
            },
            timeout=30.0
        )
        result = response.json()
        ids = result.get("ids", [])
        return success_msg(f"文档插入成功! ID: {ids}")
    except Exception as e:
        return error_msg(f"插入失败: {str(e)}")


def create_entity(name: str, entity_type: str) -> str:
    """创建实体"""
    if not name.strip():
        return error_msg("请输入实体名称")

    try:
        response = httpx.post(
            f"{API_BASE}/graph/entity",
            json={"name": name, "entity_type": entity_type},
            timeout=10.0
        )
        return success_msg(f"实体创建成功: {name} ({entity_type})")
    except Exception as e:
        return error_msg(f"创建失败: {str(e)}")


def create_relation(from_entity: str, to_entity: str, relation: str) -> str:
    """创建关系"""
    if not all([from_entity, to_entity, relation]):
        return error_msg("请填写完整的关系信息")

    try:
        httpx.post(
            f"{API_BASE}/graph/relation",
            json={
                "from_entity": from_entity,
                "to_entity": to_entity,
                "relation_type": relation
            },
            timeout=10.0
        )
        return success_msg(f"关系创建成功: {from_entity} → {relation} → {to_entity}")
    except Exception as e:
        return error_msg(f"创建失败: {str(e)}")


# ==================== 界面构建 ====================

def create_interface():
    """创建Gradio界面"""

    # 获取初始状态
    status = get_system_status()

    with gr.Blocks(title="知识图谱增强RAG系统") as demo:

        # 页面头部
        gr.HTML(get_header_html(
            "知识图谱增强混合检索 RAG 智能问答系统",
            "向量检索 + 知识图谱多路召回，提供精准的知识问答服务",
            ["FastAPI", "Milvus", "Neo4j", "阿里云LLM"]
        ))

        # 状态栏
        gr.HTML(get_status_bar_html(status))

        # 主要功能标签页
        with gr.Tabs():

            # ===== 智能问答 =====
            with gr.TabItem("智能问答"):
                with gr.Row():
                    # 输入区域
                    with gr.Column(scale=2):
                        query_input = gr.Textbox(
                            placeholder="输入问题，如：什么是机器学习？深度学习和神经网络有什么关系？",
                            lines=3,
                            label="问题",
                            show_label=True
                        )
                        top_k_slider = gr.Slider(
                            minimum=1,
                            maximum=10,
                            value=5,
                            step=1,
                            label="检索数量",
                            info="控制向量检索和图谱召回的数量"
                        )
                        ask_button = gr.Button(
                            "开始问答",
                            variant="primary"
                        )

                    # 输出区域
                    with gr.Column(scale=3):
                        answer_output = gr.HTML(
                            value=empty_hint("输入问题后点击开始问答"),
                            label="回答"
                        )

                # 来源信息
                with gr.Row():
                    sources_output = gr.HTML(
                        value=empty_hint("来源信息将在此显示"),
                        label="来源"
                    )

                # 知识图谱
                with gr.Row():
                    graph_output = gr.HTML(
                        value=empty_hint("相关知识图谱将在此展示"),
                        label="图谱"
                    )

                # 绑定事件
                ask_button.click(
                    chat_with_rag,
                    inputs=[query_input, top_k_slider],
                    outputs=[answer_output, sources_output, graph_output]
                )

            # ===== 知识图谱 =====
            with gr.TabItem("知识图谱"):
                with gr.Row():
                    # 加载控制
                    with gr.Column(scale=1):
                        limit_slider = gr.Slider(
                            minimum=10,
                            maximum=200,
                            value=50,
                            step=10,
                            label="节点数量限制"
                        )
                        load_button = gr.Button(
                            "加载完整图谱",
                            variant="primary"
                        )

                with gr.Row():
                    # 搜索控制
                    search_input = gr.Textbox(
                        placeholder="输入实体名称或关键词",
                        label="图谱搜索"
                    )
                    depth_slider = gr.Slider(
                        minimum=1,
                        maximum=5,
                        value=2,
                        step=1,
                        label="扩展深度"
                    )
                    search_button = gr.Button("搜索图谱")

                # 图谱显示区域
                with gr.Row():
                    full_graph_output = gr.HTML(
                        value=empty_hint("点击「加载完整图谱」或「搜索图谱」开始探索"),
                        label="知识图谱可视化"
                    )

                # 绑定事件
                load_button.click(
                    get_full_graph,
                    inputs=[limit_slider],
                    outputs=[full_graph_output]
                )
                search_button.click(
                    search_graph,
                    inputs=[search_input, depth_slider],
                    outputs=[full_graph_output]
                )

            # ===== 数据管理 =====
            with gr.TabItem("数据管理"):
                with gr.Row():
                    # 文档管理
                    with gr.Column():
                        gr.HTML('<div class="data-section"><h4>文档管理</h4></div>')
                        doc_text = gr.Textbox(
                            lines=4,
                            placeholder="输入文档内容...",
                            label="文档内容"
                        )
                        doc_title = gr.Textbox(
                            placeholder="文档标题",
                            label="标题"
                        )
                        doc_source = gr.Textbox(
                            placeholder="来源",
                            label="来源"
                        )
                        insert_button = gr.Button("插入文档", variant="primary")
                        insert_result = gr.HTML()

                    # 实体与关系管理
                    with gr.Column():
                        gr.HTML('<div class="data-section"><h4>实体管理</h4></div>')
                        entity_name = gr.Textbox(
                            placeholder="实体名称",
                            label="实体名称"
                        )
                        entity_type = gr.Dropdown(
                            choices=ENTITY_TYPES,
                            value="Concept",
                            label="实体类型"
                        )
                        entity_button = gr.Button("创建实体")
                        entity_result = gr.HTML()

                        gr.HTML('<div class="data-section"><h4>关系管理</h4></div>')
                        from_entity = gr.Textbox(
                            label="源实体"
                        )
                        to_entity = gr.Textbox(
                            label="目标实体"
                        )
                        relation_type = gr.Textbox(
                            placeholder="如：包含、属于、相关",
                            label="关系类型"
                        )
                        relation_button = gr.Button("创建关系")
                        relation_result = gr.HTML()

                # 绑定事件
                insert_button.click(
                    insert_document,
                    inputs=[doc_text, doc_title, doc_source],
                    outputs=[insert_result]
                )
                entity_button.click(
                    create_entity,
                    inputs=[entity_name, entity_type],
                    outputs=[entity_result]
                )
                relation_button.click(
                    create_relation,
                    inputs=[from_entity, to_entity, relation_type],
                    outputs=[relation_result]
                )

        # 页脚
        gr.HTML(
            '<div class="footer">知识图谱增强RAG系统 | FastAPI + Milvus + Neo4j + 阿里云LLM</div>'
        )

    return demo


# ==================== 主入口 ====================

if __name__ == "__main__":
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=settings.gradio_port,
        share=False,
        show_error=True,
        css=load_css("light")
    )