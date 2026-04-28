# -*- coding: utf-8 -*-
"""
DeepAgent配置文件
【此处填入你的千问API Key】
"""

# ============================================================
# 千问API配置 - 请在下方填入你的千问API Key
# ============================================================
QIANWEN_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # 【此处填入你的千问API Key】

# 千问API配置
QIANWEN_API_BASE = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QIANWEN_MODEL = "qwen-plus"  # 可选: qwen-turbo, qwen-plus, qwen-max

# 模型参数配置
MODEL_CONFIG = {
    "temperature": 0.7,
    "max_tokens": 4096,
    "top_p": 0.9,
}

# Flask配置
FLASK_CONFIG = {
    "host": "0.0.0.0",
    "port": 5000,
    "debug": True
}
