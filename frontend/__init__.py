"""
前端模块
"""
from .theme import LIGHT_THEME, DARK_THEME, ENTITY_TYPES
from .gradio_app import create_interface

__all__ = ["create_interface", "LIGHT_THEME", "DARK_THEME", "ENTITY_TYPES"]