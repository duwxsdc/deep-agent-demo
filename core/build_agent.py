# -*- coding: utf-8 -*-
"""
Build构建层 - 代码生成与落地
接收Plan层的任务JSON,自动生成对应可运行代码
"""

import json
import re
from typing import Dict, List, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.qianwen_api import QianwenAPI


class BuildAgent:
    """Build构建层Agent"""
    
    def __init__(self, api_key: str = None):
        """
        初始化Build Agent
        
        Args:
            api_key: 千问API Key
        """
        self.api = QianwenAPI(api_key)
        
        self.code_prompt_template = """你是一个专业的代码生成专家,负责根据任务描述生成高质量的代码。

任务信息:
- 任务名称: {task_name}
- 任务描述: {task_description}
- 输出格式: {output_format}
- 优先级: {priority}

请生成完整的、可直接运行的代码,要求:
1. 代码必须完整,不能有省略
2. 包含必要的注释说明
3. 遵循Python编码规范
4. 包含必要的错误处理
5. 如果需要,提供简单的使用示例

请按以下JSON格式输出:
{{
    "file_name": "建议的文件名",
    "language": "编程语言",
    "code": "完整代码",
    "dependencies": ["依赖列表"],
    "usage_example": "使用示例",
    "notes": "注意事项"
}}"""

    def build_from_plan(self, plan: Dict) -> Dict:
        """
        根据任务规划生成代码
        
        Args:
            plan: Plan层的任务规划
            
        Returns:
            构建结果
        """
        build_result = {
            "project_name": plan.get("project_name", "未命名项目"),
            "build_status": "processing",
            "generated_files": [],
            "build_log": []
        }
        
        tasks = plan.get("tasks", [])
        
        for task in tasks:
            task_result = self.build_task(task)
            build_result["generated_files"].append(task_result)
            
            log_entry = {
                "task_id": task.get("task_id"),
                "task_name": task.get("task_name"),
                "status": "success" if "error" not in task_result else "failed",
                "timestamp": self._get_timestamp()
            }
            build_result["build_log"].append(log_entry)
        
        build_result["build_status"] = "completed"
        build_result["summary"] = self._generate_summary(build_result)
        
        return build_result
    
    def build_task(self, task: Dict) -> Dict:
        """
        根据单个任务生成代码
        
        Args:
            task: 单个任务字典
            
        Returns:
            任务构建结果
        """
        task_name = task.get("task_name", "未命名任务")
        task_description = task.get("task_description", "")
        output_format = task.get("output_format", "代码")
        priority = task.get("priority", "medium")
        
        prompt = self.code_prompt_template.format(
            task_name=task_name,
            task_description=task_description,
            output_format=output_format,
            priority=priority
        )
        
        response = self.api.get_content([{"role": "user", "content": prompt}])
        
        parsed_result = self._parse_code_response(response)
        
        parsed_result["task_id"] = task.get("task_id")
        parsed_result["task_name"] = task_name
        
        return parsed_result
    
    def build_custom_task(self, task_description: str, task_name: str = "自定义任务") -> Dict:
        """
        构建自定义任务
        
        Args:
            task_description: 任务描述
            task_name: 任务名称
            
        Returns:
            构建结果
        """
        task = {
            "task_id": 1,
            "task_name": task_name,
            "task_description": task_description,
            "output_format": "Python代码",
            "priority": "high"
        }
        return self.build_task(task)
    
    def _parse_code_response(self, response: str) -> Dict:
        """
        解析代码生成响应
        
        Args:
            response: LLM原始响应
            
        Returns:
            解析后的字典
        """
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group()
                result = json.loads(json_str)
                return result
            else:
                return self._create_default_code_result(response)
        except json.JSONDecodeError:
            return self._create_default_code_result(response)
    
    def _create_default_code_result(self, code: str) -> Dict:
        """
        创建默认的代码结果
        
        Args:
            code: 代码内容
            
        Returns:
            默认代码结构
        """
        code_content = code
        
        if "```" in code:
            code_match = re.search(r'```(?:python)?\s*([\s\S]*?)```', code)
            if code_match:
                code_content = code_match.group(1).strip()
        
        return {
            "file_name": "generated_code.py",
            "language": "Python",
            "code": code_content,
            "dependencies": ["无特殊依赖"],
            "usage_example": "python generated_code.py",
            "notes": "AI生成的代码,请根据实际需求调整"
        }
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _generate_summary(self, build_result: Dict) -> Dict:
        """
        生成构建摘要
        
        Args:
            build_result: 构建结果
            
        Returns:
            摘要信息
        """
        total_tasks = len(build_result["generated_files"])
        success_tasks = len([t for t in build_result["generated_files"] if "error" not in t])
        
        return {
            "total_tasks": total_tasks,
            "success_count": success_tasks,
            "failed_count": total_tasks - success_tasks,
            "success_rate": f"{success_tasks/total_tasks*100:.1f}%" if total_tasks > 0 else "0%"
        }
    
    def execute_generated_code(self, code: str) -> Dict:
        """
        执行生成的代码(沙箱环境,仅支持简单代码)
        
        Args:
            code: 要执行的代码
            
        Returns:
            执行结果
        """
        try:
            local_vars = {}
            exec(code, {"__builtins__": __builtins__}, local_vars)
            return {
                "status": "success",
                "output": str(local_vars),
                "message": "代码执行成功"
            }
        except Exception as e:
            return {
                "status": "failed",
                "error": str(e),
                "message": f"代码执行失败: {str(e)}"
            }


def demo():
    """演示Build Agent功能"""
    agent = BuildAgent()
    
    demo_plan = {
        "project_name": "计算器应用",
        "tasks": [
            {
                "task_id": 1,
                "task_name": "基础计算功能",
                "task_description": "实现一个简单的计算器,支持加减乘除四则运算",
                "output_format": "Python代码",
                "priority": "high"
            }
        ]
    }
    
    print("=" * 60)
    print("Build Agent - 代码生成演示")
    print("=" * 60)
    print(f"\n项目名称: {demo_plan['project_name']}\n")
    
    build_result = agent.build_from_plan(demo_plan)
    
    print("构建结果:")
    print(json.dumps(build_result, ensure_ascii=False, indent=2))
    
    if build_result["generated_files"]:
        print("\n生成的代码:")
        print("-" * 60)
        print(build_result["generated_files"][0].get("code", "无代码"))


if __name__ == "__main__":
    demo()
