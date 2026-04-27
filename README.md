# DeepAgent - 轻量化Agent工程

## 项目基础信息

**项目名称:** DeepAgent Demo  
**核心功能:** 基于Plan+Build双核心架构的智能任务规划与代码生成系统  
**技术栈:** Python 3.8+, Flask, HTML/CSS/JS, 阿里千问API  

## 架构设计

### 架构示意图

```
┌─────────────────────────────────────────────────────────┐
│                    DeepAgent 系统架构                     │
└─────────────────────────────────────────────────────────┘

┌──────────────┐
│  前端界面      │  HTML/CSS/JS + Flask
│  (index.html) │  - 输入API Key
└──────┬───────┘  - 输入需求
       │          - 展示结果
       ▼
┌──────────────┐
│  Flask后端    │  app.py
│  (API接口)    │  - /api/set_key
└──────┬───────┘  - /api/plan
       │          - /api/build
       ▼          - /api/execute_full
┌──────────────┐
│  Plan规划层   │  plan_agent.py
│              │  - 需求分析
└──────┬───────┘  - 任务拆解
       │          - JSON输出
       ▼
┌──────────────┐
│  Build构建层  │  build_agent.py
│              │  - 任务解析
└──────┬───────┘  - 代码生成
       │          - 功能落地
       ▼
┌──────────────┐
│  千问API封装  │  qianwen_api.py
│              │  - 统一API调用
└──────────────┘  - 异常处理
                  - 参数适配
```

### 模块依赖关系

```
config/config.py (配置文件)
       ↓
core/qianwen_api.py (API封装)
       ↓
├── core/plan_agent.py (Plan层)
└── core/build_agent.py (Build层)
       ↓
app.py (Flask应用)
       ↓
frontend/templates/index.html (前端页面)
```

## 目录结构

```
deep-agent-demo/
├── config/
│   └── config.py              # 配置文件
├── core/
│   ├── __init__.py            # 模块初始化
│   ├── qianwen_api.py         # 千问API封装
│   ├── plan_agent.py          # Plan规划层
│   └── build_agent.py         # Build构建层
├── frontend/
│   ├── static/                # 静态资源目录
│   └── templates/
│       └── index.html         # 前端页面
├── tests/
│   └── test_agent.py          # 测试用例
├── app.py                     # Flask应用入口
├── requirements.txt           # 依赖文件
└── README.md                  # 本文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API Key

编辑 `config/config.py` 文件,找到以下行:

```python
QIANWEN_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"  # 【此处填入你的千问API Key】
```

将 `sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx` 替换为你的千问API Key。

或者在Web界面直接输入API Key。

### 3. 启动服务

```bash
python app.py
```

访问 http://localhost:5000 即可使用。

## 功能模块说明

### Plan规划层 (plan_agent.py)

**功能:** 接收用户自然语言需求,自动拆解为结构化任务清单

**输出格式:** 标准JSON,包含:
- project_name: 项目名称
- project_description: 项目描述
- tasks: 任务列表
  - task_id: 任务ID
  - task_name: 任务名称
  - task_description: 任务描述
  - priority: 优先级(high/medium/low)
  - dependencies: 依赖任务ID
  - estimated_time: 预估时间
- execution_order: 执行顺序

### Build构建层 (build_agent.py)

**功能:** 接收Plan层的任务JSON,自动生成对应可运行代码

**输出格式:**
- file_name: 建议文件名
- language: 编程语言
- code: 完整代码
- dependencies: 依赖列表
- usage_example: 使用示例

### 前端界面 (index.html)

**功能:**
- API Key配置入口
- 需求输入文本框
- Plan结果展示
- Build代码展示
- 完整流程一键执行

## 测试验证

### 运行测试用例

```bash
python tests/test_agent.py
```

### 测试示例

**示例1: 待办事项管理**
```
输入需求: 开发一个简单的待办事项管理应用,支持添加、删除、修改任务
```

**示例2: 计算器应用**
```
输入需求: 实现一个基础计算器,支持加减乘除运算
```

## 常见问题排查

### 1. API Key错误

**错误信息:** "请先在config/config.py中配置你的千问API Key!"

**解决方案:** 
- 确保已在config/config.py中正确配置API Key
- 或在Web界面输入API Key

### 2. 网络连接失败

**错误信息:** "请求超时,请检查网络连接"

**解决方案:**
- 检查网络连接是否正常
- 确认能否访问 https://dashscope.aliyuncs.com
- 尝试使用代理或更换网络环境

### 3. 端口占用

**错误信息:** "Address already in use"

**解决方案:**
- 修改config/config.py中的port配置
- 或关闭占用5000端口的程序

### 4. 依赖安装失败

**解决方案:**
```bash
pip install --upgrade pip
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 5. JSON解析错误

**现象:** Plan或Build结果解析失败

**解决方案:**
- 系统会自动生成默认任务结构
- 检查API返回是否正常
- 尝试重新执行

## 环境要求

- Python 3.8 或更高版本
- 网络连接(用于调用千问API)
- 现代浏览器(Chrome/Firefox/Edge等)

## 许可证

MIT License
"# deep-agent-demo" 
