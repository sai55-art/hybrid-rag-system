"""
主题配置 - 统一颜色系统和样式管理
支持亮色/暗色主题切换
"""

from typing import Dict, Any
from dataclasses import dataclass, field


@dataclass
class ColorPalette:
    """颜色定义"""
    # 主色调
    primary: str = "#2563eb"
    primary_hover: str = "#1d4ed8"
    primary_light: str = "#dbeafe"

    # 成功/警告/错误
    success: str = "#22c55e"
    success_bg: str = "#f0fdf4"
    warning: str = "#f59e0b"
    warning_bg: str = "#fffbeb"
    error: str = "#ef4444"
    error_bg: str = "#fef2f2"

    # 文字颜色
    text_primary: str = "#111827"
    text_secondary: str = "#6b7280"
    text_muted: str = "#9ca3af"
    text_inverse: str = "#ffffff"

    # 背景
    bg_primary: str = "#ffffff"
    bg_secondary: str = "#f0f4f8"
    bg_tertiary: str = "#f9fafb"

    # 边框
    border_primary: str = "#d1d5db"
    border_secondary: str = "#e5e7eb"
    border_focus: str = "#2563eb"

    # 图谱节点颜色
    graph_concept: str = "#22c55e"
    graph_person: str = "#ef4444"
    graph_technology: str = "#2563eb"
    graph_org: str = "#f59e0b"
    graph_event: str = "#8b5cf6"


@dataclass
class DarkColorPalette:
    """暗色主题颜色"""
    primary: str = "#3b82f6"
    primary_hover: str = "#2563eb"
    primary_light: str = "#1e3a5f"

    success: str = "#4ade80"
    success_bg: str = "#14532d"
    warning: str = "#fbbf24"
    warning_bg: str = "#78350f"
    error: str = "#f87171"
    error_bg: str = "#7f1d1d"

    text_primary: str = "#f9fafb"
    text_secondary: str = "#d1d5db"
    text_muted: str = "#9ca3af"
    text_inverse: str = "#111827"

    bg_primary: str = "#1f2937"
    bg_secondary: str = "#111827"
    bg_tertiary: str = "#374151"

    border_primary: str = "#4b5563"
    border_secondary: str = "#374151"
    border_focus: str = "#3b82f6"

    graph_concept: str = "#4ade80"
    graph_person: str = "#f87171"
    graph_technology: str = "#60a5fa"
    graph_org: str = "#fbbf24"
    graph_event: str = "#a78bfa"


# 主题实例
LIGHT_THEME = ColorPalette()
DARK_THEME = DarkColorPalette()


def get_css_variables(theme: ColorPalette) -> str:
    """生成 CSS 变量字符串"""
    return f"""
:root {{
    --color-primary: {theme.primary};
    --color-primary-hover: {theme.primary_hover};
    --color-primary-light: {theme.primary_light};

    --color-success: {theme.success};
    --color-success-bg: {theme.success_bg};
    --color-warning: {theme.warning};
    --color-warning-bg: {theme.warning_bg};
    --color-error: {theme.error};
    --color-error-bg: {theme.error_bg};

    --text-primary: {theme.text_primary};
    --text-secondary: {theme.text_secondary};
    --text-muted: {theme.text_muted};
    --text-inverse: {theme.text_inverse};

    --bg-primary: {theme.bg_primary};
    --bg-secondary: {theme.bg_secondary};
    --bg-tertiary: {theme.bg_tertiary};

    --border-primary: {theme.border_primary};
    --border-secondary: {theme.border_secondary};
    --border-focus: {theme.border_focus};

    --graph-concept: {theme.graph_concept};
    --graph-person: {theme.graph_person};
    --graph-tech: {theme.graph_technology};
    --graph-org: {theme.graph_org};
    --graph-event: {theme.graph_event};
}}
"""


# 图谱节点类型映射
NODE_TYPE_COLORS: Dict[str, str] = {
    "Concept": "var(--graph-concept)",
    "Person": "var(--graph-person)",
    "Technology": "var(--graph-tech)",
    "Organization": "var(--graph-org)",
    "Event": "var(--graph-event)",
}

# 实体类型列表
ENTITY_TYPES = ["Concept", "Person", "Organization", "Technology", "Event"]