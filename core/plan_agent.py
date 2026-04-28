# -*- coding: utf-8 -*-
"""
Plan规划层 - 任务拆解与规划
接收用户自然语言需求,自动拆解为结构化任务清单
"""

import json
import re
from typing import Dict, List, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.qianwen_api import QianwenAPI


class PlanAgent:
    """Plan规划层Agent"""
    
    def __init__(self, api_key: str = None):
        """
        初始化Plan Agent
        
        Args:
            api_key: 千问API Key
        """
        self.api = QianwenAPI(api_key)
        
        self.system_prompt = """你是一个专业的任务规划专家,负责将用户需求拆解为结构化的任务清单。

你需要按照以下JSON格式输出任务列表:
{
    "project_name": "项目名称",
    "project_description": "项目描述",
    "tasks": [
        {
            "task_id": 1,
            "task_name": "任务名称",
            "task_description": "任务详细描述",
            "priority": "high/medium/low",
            "dependencies": [],
            "estimated_time": "预估时间",
            "output_format": "输出格式说明"
        }
    ],
    "execution_order": [1, 2, 3],
    "total_estimated_time": "总预估时间"
}

要求:
1. 每个任务必须清晰明确,可独立执行
2. 任务之间要有合理的依赖关系
3. 优先级分为high/medium/low
4. execution_order表示任务执行顺序
5. 必须输出标准JSON格式,不要包含其他文字说明"""

    def plan(self, user_requirement: str) -> Dict:
        """
        执行任务规划
        
        Args:
            user_requirement: 用户需求描述
            
        Returns:
            结构化的任务清单
        """
        user_prompt = f"""请分析以下用户需求,并拆解为详细的任务清单:

用户需求: {user_requirement}

请输出标准JSON格式的任务清单。"""

        response = self.api.chat_with_system(self.system_prompt, user_prompt)
        
        parsed_result = self._parse_response(response)
        
        parsed_result["original_requirement"] = user_requirement
        parsed_result["status"] = "success" if "error" not in parsed_result else "failed"
        
        return parsed_result
    
    def _parse_response(self, response: str) -> Dict:
        """
        解析LLM响应,提取JSON
        
        Args:
            response: LLM原始响应
            
        Returns:
            解析后的字典
        """
        try:
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)
            else:
                return self._create_default_plan(response)
        except json.JSONDecodeError:
            return self._create_default_plan(response)
    
    def _create_default_plan(self, description: str) -> Dict:
        """
        创建默认的任务规划
        
        Args:
            description: 需求描述
            
        Returns:
            默认任务结构
        """
        return {
            "project_name": "用户需求项目",
            "project_description": description,
            "tasks": [
                {
                    "task_id": 1,
                    "task_name": "需求分析",
                    "task_description": "分析用户需求,明确功能点",
                    "priority": "high",
                    "dependencies": [],
                    "estimated_time": "10分钟",
                    "output_format": "需求文档"
                },
                {
                    "task_id": 2,
                    "task_name": "方案设计",
                    "task_description": "设计实现方案",
                    "priority": "high",
                    "dependencies": [1],
                    "estimated_time": "15分钟",
                    "output_format": "设计文档"
                },
                {
                    "task_id": 3,
                    "task_name": "代码实现",
                    "task_description": "编写功能代码",
                    "priority": "high",
                    "dependencies": [2],
                    "estimated_time": "30分钟",
                    "output_format": "源代码"
                }
            ],
            "execution_order": [1, 2, 3],
            "total_estimated_time": "55分钟",
            "error": "无法解析标准JSON,已生成默认任务"
        }
    
    def validate_plan(self, plan: Dict) -> Dict:
        """
        验证任务规划的完整性
        
        Args:
            plan: 任务规划字典
            
        Returns:
            验证结果
        """
        required_fields = ["project_name", "tasks", "execution_order"]
        missing_fields = [field for field in required_fields if field not in plan]
        
        validation_result = {
            "is_valid": len(missing_fields) == 0,
            "missing_fields": missing_fields,
            "task_count": len(plan.get("tasks", [])),
            "recommendations": []
        }
        
        if not validation_result["is_valid"]:
            validation_result["recommendations"].append(
                f"缺少必要字段: {', '.join(missing_fields)}"
            )
        
        return validation_result
    
    def optimize_plan(self, plan: Dict) -> Dict:
        """
        优化任务规划
        
        Args:
            plan: 原始任务规划
            
        Returns:
            优化后的任务规划
        """
        if "tasks" not in plan:
            return plan
        
        tasks = plan["tasks"]
        
        for i, task in enumerate(tasks):
            if "priority" not in task:
                task["priority"] = "medium"
            if "dependencies" not in task:
                task["dependencies"] = []
        
        high_priority = [t for t in tasks if t.get("priority") == "high"]
        medium_priority = [t for t in tasks if t.get("priority") == "medium"]
        low_priority = [t for t in tasks if t.get("priority") == "low"]
        
        plan["tasks"] = high_priority + medium_priority + low_priority
        plan["execution_order"] = [t["task_id"] for t in plan["tasks"]]
        
        return plan


def demo():
    """演示Plan Agent功能"""
    agent = PlanAgent()
    
    requirement = "开发一个简单的待办事项管理应用,支持添加、删除、修改任务"
    
    print("=" * 60)
    print("Plan Agent - 任务规划演示")
    print("=" * 60)
    print(f"\n用户需求: {requirement}\n")
    
    plan = agent.plan(requirement)
    
    print("任务规划结果:")
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    
    validation = agent.validate_plan(plan)
    print(f"\n验证结果: {validation}")


if __name__ == "__main__":
    demo()
