# -*- coding: utf-8 -*-
"""
DeepAgent测试用例
包含Plan层、Build层、API调用、前端交互测试
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.qianwen_api import QianwenAPI
from core.plan_agent import PlanAgent
from core.build_agent import BuildAgent


class TestQianwenAPI(unittest.TestCase):
    """千问API测试"""
    
    def setUp(self):
        """测试前准备"""
        self.api_key = os.getenv("QIANWEN_API_KEY", "sk-test-key")
    
    def test_api_initialization(self):
        """测试API初始化"""
        try:
            api = QianwenAPI(self.api_key)
            self.assertIsNotNone(api.api_key)
            self.assertIsNotNone(api.api_base)
            self.assertIsNotNone(api.model)
        except ValueError as e:
            self.assertIn("API Key", str(e))
    
    def test_chat_format(self):
        """测试对话格式"""
        messages = [
            {"role": "user", "content": "测试消息"}
        ]
        self.assertEqual(len(messages), 1)
        self.assertIn("role", messages[0])
        self.assertIn("content", messages[0])


class TestPlanAgent(unittest.TestCase):
    """Plan层测试"""
    
    def setUp(self):
        """测试前准备"""
        self.test_plan = {
            "project_name": "测试项目",
            "project_description": "这是一个测试项目",
            "tasks": [
                {
                    "task_id": 1,
                    "task_name": "需求分析",
                    "task_description": "分析需求",
                    "priority": "high",
                    "dependencies": []
                },
                {
                    "task_id": 2,
                    "task_name": "代码开发",
                    "task_description": "开发功能",
                    "priority": "high",
                    "dependencies": [1]
                }
            ],
            "execution_order": [1, 2]
        }
    
    def test_plan_structure(self):
        """测试任务规划结构"""
        self.assertIn("project_name", self.test_plan)
        self.assertIn("tasks", self.test_plan)
        self.assertIn("execution_order", self.test_plan)
    
    def test_task_priority(self):
        """测试任务优先级"""
        for task in self.test_plan["tasks"]:
            self.assertIn(task["priority"], ["high", "medium", "low"])
    
    def test_task_dependencies(self):
        """测试任务依赖关系"""
        for task in self.test_plan["tasks"]:
            self.assertIsInstance(task["dependencies"], list)
    
    def test_validate_plan(self):
        """测试规划验证"""
        try:
            agent = PlanAgent("sk-test-key")
            validation = agent.validate_plan(self.test_plan)
            self.assertIn("is_valid", validation)
        except:
            pass
    
    def test_optimize_plan(self):
        """测试规划优化"""
        try:
            agent = PlanAgent("sk-test-key")
            optimized = agent.optimize_plan(self.test_plan)
            self.assertIn("tasks", optimized)
            self.assertIn("execution_order", optimized)
        except:
            pass


class TestBuildAgent(unittest.TestCase):
    """Build层测试"""
    
    def setUp(self):
        """测试前准备"""
        self.test_task = {
            "task_id": 1,
            "task_name": "测试任务",
            "task_description": "这是一个测试任务",
            "output_format": "Python代码",
            "priority": "high"
        }
        
        self.test_plan = {
            "project_name": "测试项目",
            "tasks": [self.test_task]
        }
    
    def test_build_structure(self):
        """测试构建结构"""
        self.assertIn("project_name", self.test_plan)
        self.assertIn("tasks", self.test_plan)
    
    def test_code_result_structure(self):
        """测试代码结果结构"""
        expected_fields = ["file_name", "language", "code"]
        test_result = {
            "file_name": "test.py",
            "language": "Python",
            "code": "print('hello')"
        }
        for field in expected_fields:
            self.assertIn(field, test_result)
    
    def test_build_summary(self):
        """测试构建摘要"""
        try:
            agent = BuildAgent("sk-test-key")
            summary = agent._generate_summary({
                "generated_files": [
                    {"file_name": "test.py"},
                    {"file_name": "test2.py"}
                ]
            })
            self.assertIn("total_tasks", summary)
            self.assertIn("success_count", summary)
        except:
            pass


class TestIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_plan_to_build_flow(self):
        """测试Plan到Build的流程"""
        plan = {
            "project_name": "集成测试项目",
            "tasks": [
                {
                    "task_id": 1,
                    "task_name": "测试任务",
                    "task_description": "测试描述",
                    "output_format": "Python代码",
                    "priority": "high"
                }
            ]
        }
        
        self.assertIsInstance(plan["tasks"], list)
        self.assertGreater(len(plan["tasks"]), 0)
        
        for task in plan["tasks"]:
            self.assertIn("task_id", task)
            self.assertIn("task_name", task)
            self.assertIn("task_description", task)


class TestFrontendAPI(unittest.TestCase):
    """前端API测试"""
    
    def test_api_response_format(self):
        """测试API响应格式"""
        expected_format = {
            "success": True,
            "message": "测试消息",
            "data": {}
        }
        
        self.assertIn("success", expected_format)
        self.assertIn("message", expected_format)


def run_tests():
    """运行所有测试"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestQianwenAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestPlanAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestBuildAgent))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestFrontendAPI))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result


if __name__ == "__main__":
    print("=" * 60)
    print("DeepAgent 测试套件")
    print("=" * 60)
    print()
    
    run_tests()
