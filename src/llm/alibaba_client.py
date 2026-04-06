"""
阿里云LLM客户端模块
使用OpenAI兼容格式调用阿里云qwen-plus模型
"""
from typing import List, Dict, Any, Optional
import httpx
from openai import OpenAI
from config import settings


class AlibabaLLMClient:
    """阿里云LLM API调用类"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        """
        初始化阿里云LLM客户端

        Args:
            api_key: API密钥
            base_url: API基础URL
            model: 模型名称
        """
        self.api_key = api_key or settings.alibaba_api_key
        self.base_url = base_url or settings.alibaba_base_url
        self.model = model or settings.alibaba_model

        # 初始化OpenAI客户端（阿里云兼容OpenAI API格式）
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        print(f"[LLM] 阿里云客户端初始化完成，模型: {self.model}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        对话接口

        Args:
            messages: 消息列表，格式为 [{"role": "user/assistant/system", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大输出token数

        Returns:
            模型回复内容
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[LLM] 调用失败: {e}")
            return f"抱歉，生成回复时出现错误: {str(e)}"

    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        文本生成接口

        Args:
            prompt: 输入提示
            temperature: 温度参数
            max_tokens: 最大输出token数

        Returns:
            生成的文本
        """
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, temperature, max_tokens)

    def chat_with_context(
        self,
        query: str,
        context: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        RAG问答接口，结合检索上下文生成回复

        Args:
            query: 用户查询
            context: 检索到的上下文信息
            system_prompt: 系统提示（可选）
            temperature: 温度参数
            max_tokens: 最大输出token数

        Returns:
            生成的回复
        """
        # 默认系统提示
        if system_prompt is None:
            system_prompt = """你是一个智能问答助手。请根据给定的上下文信息回答用户的问题。
回答要求：
1. 答案要准确、简洁，直接回答用户问题
2. 如果上下文中有相关信息，请引用并说明来源
3. 如果上下文信息不足以回答问题，请诚实说明并给出你的理解
4. 回答时保持专业、友好的语气"""

        # 构建消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"上下文信息：\n{context}\n\n用户问题：{query}\n\n请根据上下文回答问题："}
        ]

        return self.chat(messages, temperature, max_tokens)

    def classify_intent(
        self,
        query: str,
        temperature: float = 0.3
    ) -> str:
        """
        意图分类接口

        Args:
            query: 用户查询
            temperature: 温度参数（使用较低值以获得更确定的结果）

        Returns:
            意图类型：reasoning / retrieval / hybrid
        """
        system_prompt = """你是一个意图分类器。请分析用户的问题，判断其主要意图类型。

意图类型定义：
- reasoning：需要多步推理、比较分析、因果关系推断的问题（如：为什么、如何、比较一下）
- retrieval：需要查找具体事实、数据、定义的问题（如：是什么、定义、时间、地点）
- hybrid：同时需要检索事实和推理分析的问题

请直接返回意图类型（reasoning/retrieval/hybrid），不要返回其他内容。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        result = self.chat(messages, temperature, max_tokens=20)
        # 清理结果
        result = result.strip().lower()
        if result in ["reasoning", "retrieval", "hybrid"]:
            return result
        # 默认返回hybrid
        return "hybrid"

    def extract_keywords(
        self,
        query: str,
        temperature: float = 0.3
    ) -> List[str]:
        """
        从查询中提取关键词（用于图谱检索）

        Args:
            query: 用户查询
            temperature: 温度参数

        Returns:
            关键词列表
        """
        system_prompt = """你是一个关键词提取器。请从用户问题中提取核心关键词。
关键词提取规则：
1. 提取问题中的核心概念、实体名称
2. 忽略停用词（如：的、是、什么、如何、为什么）
3. 返回JSON数组格式，如：["关键词1", "关键词2"]

请直接返回关键词数组，不要返回其他内容。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]

        result = self.chat(messages, temperature, max_tokens=100)

        # 尝试解析JSON
        try:
            import json
            keywords = json.loads(result.strip())
            if isinstance(keywords, list):
                return keywords
        except:
            pass

        # 简单分割处理
        keywords = [k.strip() for k in result.replace("[", "").replace("]", "").replace('"', "").split(",")]
        return [k for k in keywords if k and len(k) > 1]

    def get_model_info(self) -> Dict[str, str]:
        """获取模型信息"""
        return {
            "model": self.model,
            "base_url": self.base_url,
            "provider": "Alibaba Cloud (DashScope)"
        }


# 创建全局实例（延迟加载）
_llm_instance: Optional[AlibabaLLMClient] = None


def get_llm_client() -> AlibabaLLMClient:
    """获取全局LLM实例（单例模式）"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = AlibabaLLMClient()
    return _llm_instance