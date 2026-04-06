"""
意图识别模块
判断用户查询的类型：推理问题 / 检索问题 / 混合问题
"""
from typing import Optional
from enum import Enum
import re
from config import settings


class IntentType(Enum):
    """意图类型枚举"""
    REASONING = "reasoning"  # 推理问题：需要多步推理、分析
    RETRIEVAL = "retrieval"  # 检索问题：需要具体事实、数据
    HYBRID = "hybrid"        # 混合问题：同时需要检索和推理


class IntentClassifier:
    """意图分类器"""

    # 推理问题关键词
    REASONING_KEYWORDS = [
        "为什么", "如何", "怎么", "怎样", "比较", "分析", "区别", "差异",
        "原因", "影响", "导致", "关系", "联系", "原理", "机制",
        "优缺点", "利弊", "评价", "看法", "观点", "应该", "建议"
    ]

    # 检索问题关键词
    RETRIEVAL_KEYWORDS = [
        "是什么", "定义", "概念", "介绍", "概述", "简介",
        "时间", "日期", "地点", "位置", "人物", "作者",
        "数量", "数值", "多少", "列出", "列举", "包含", "有哪些"
    ]

    def __init__(self, use_llm: bool = True):
        """
        初始化意图分类器

        Args:
            use_llm: 是否使用LLM进行分类（更准确但更慢）
        """
        self.use_llm = use_llm
        print("[Intent] 意图分类器初始化完成")

    def classify(self, query: str) -> IntentType:
        """
        分类查询意图

        Args:
            query: 用户查询

        Returns:
            IntentType枚举值
        """
        # 规则匹配优先
        intent = self._rule_based_classify(query)

        # 如果规则不确定且启用LLM，使用LLM分类
        if intent == IntentType.HYBRID and self.use_llm:
            try:
                from src.llm.alibaba_client import get_llm_client
                llm = get_llm_client()
                llm_intent = llm.classify_intent(query)
                if llm_intent in ["reasoning", "retrieval", "hybrid"]:
                    return IntentType(llm_intent)
            except Exception as e:
                print(f"[Intent] LLM分类失败，使用规则结果: {e}")

        return intent

    def _rule_based_classify(self, query: str) -> IntentType:
        """
        规则匹配分类

        Args:
            query: 用户查询

        Returns:
            IntentType枚举值
        """
        query_lower = query.lower()

        # 统计关键词匹配
        reasoning_count = sum(1 for kw in self.REASONING_KEYWORDS if kw in query)
        retrieval_count = sum(1 for kw in self.RETRIEVAL_KEYWORDS if kw in query)

        # 根据匹配数量判断
        if reasoning_count > retrieval_count and reasoning_count >= 2:
            return IntentType.REASONING
        elif retrieval_count > reasoning_count and retrieval_count >= 2:
            return IntentType.RETRIEVAL
        elif reasoning_count > 0 and retrieval_count > 0:
            return IntentType.HYBRID
        else:
            # 默认为hybrid
            return IntentType.HYBRID

    def get_intent_str(self, query: str) -> str:
        """
        获取意图字符串表示

        Args:
            query: 用户查询

        Returns:
            意图字符串：reasoning / retrieval / hybrid
        """
        intent = self.classify(query)
        return intent.value

    def get_retrieval_strategy(self, query: str) -> dict:
        """
        根据意图获取检索策略

        Args:
            query: 用户查询

        Returns:
            检索策略配置
        """
        intent = self.classify(query)

        if intent == IntentType.REASONING:
            # 推理问题：侧重图谱检索（获取关系信息）
            return {
                "vector_weight": 0.3,
                "graph_weight": 0.7,
                "use_graph_depth": 3,
                "reason": "推理问题需要更多关系信息"
            }
        elif intent == IntentType.RETRIEVAL:
            # 检索问题：侧重向量检索（获取具体事实）
            return {
                "vector_weight": 0.8,
                "graph_weight": 0.2,
                "use_graph_depth": 1,
                "reason": "检索问题需要精确的事实匹配"
            }
        else:
            # 混合问题：平衡检索
            return {
                "vector_weight": settings.vector_weight,
                "graph_weight": settings.graph_weight,
                "use_graph_depth": 2,
                "reason": "混合问题需要综合检索"
            }


# 创建全局实例（延迟加载）
_classifier_instance: Optional[IntentClassifier] = None


def get_intent_classifier() -> IntentClassifier:
    """获取全局意图分类器实例"""
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = IntentClassifier()
    return _classifier_instance