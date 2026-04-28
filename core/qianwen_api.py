# -*- coding: utf-8 -*-
"""
千问API封装工具类
统一封装千问API调用逻辑,支持OpenAI兼容接口
"""

import requests
import json
from typing import Dict, List, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.config import QIANWEN_API_KEY, QIANWEN_API_BASE, QIANWEN_MODEL, MODEL_CONFIG


class QianwenAPI:
    """千问API封装类"""
    
    def __init__(self, api_key: str = None):
        """
        初始化千问API
        
        Args:
            api_key: 千问API Key,如不传入则使用配置文件中的Key
        """
        self.api_key = api_key or QIANWEN_API_KEY
        self.api_base = QIANWEN_API_BASE
        self.model = QIANWEN_MODEL
        self.config = MODEL_CONFIG
        
        if not self.api_key or self.api_key == "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx":
            raise ValueError("请先在config/config.py中配置你的千问API Key!")
    
    def chat(self, 
             messages: List[Dict], 
             temperature: float = None,
             max_tokens: int = None,
             top_p: float = None) -> Dict:
        """
        调用千问对话API
        
        Args:
            messages: 对话消息列表,格式: [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大token数
            top_p: top_p参数
            
        Returns:
            API响应字典
        """
        url = f"{self.api_base}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.config["temperature"],
            "max_tokens": max_tokens or self.config["max_tokens"],
            "top_p": top_p or self.config["top_p"]
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            return {"error": "请求超时,请检查网络连接"}
        except requests.exceptions.RequestException as e:
            return {"error": f"请求失败: {str(e)}"}
        except json.JSONDecodeError:
            return {"error": "响应解析失败"}
    
    def get_content(self, messages: List[Dict]) -> str:
        """
        简化调用方法,直接返回生成的内容
        
        Args:
            messages: 对话消息列表
            
        Returns:
            生成的文本内容
        """
        result = self.chat(messages)
        
        if "error" in result:
            return f"错误: {result['error']}"
        
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "错误: 响应格式异常"
    
    def chat_with_system(self, 
                         system_prompt: str, 
                         user_message: str) -> str:
        """
        带系统提示的对话
        
        Args:
            system_prompt: 系统提示词
            user_message: 用户消息
            
        Returns:
            生成的文本内容
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        return self.get_content(messages)


def test_api_connection():
    """测试API连接"""
    try:
        api = QianwenAPI()
        result = api.get_content([{"role": "user", "content": "你好,请回复'连接成功'"}])
        print(f"API测试结果: {result}")
        return "连接成功" in result or "错误" not in result
    except Exception as e:
        print(f"API测试失败: {str(e)}")
        return False


if __name__ == "__main__":
    test_api_connection()
