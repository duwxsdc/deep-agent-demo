# -*- coding: utf-8 -*-
"""
DeepAgent Flask应用入口
提供Web界面和API接口
"""

from flask import Flask, render_template, request, jsonify
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.plan_agent import PlanAgent
from core.build_agent import BuildAgent
from config.config import FLASK_CONFIG

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False

plan_agent = None
build_agent = None


def init_agents(api_key: str):
    """
    初始化Agent
    
    Args:
        api_key: 千问API Key
    """
    global plan_agent, build_agent
    plan_agent = PlanAgent(api_key)
    build_agent = BuildAgent(api_key)


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/set_key', methods=['POST'])
def set_key():
    """设置API Key"""
    try:
        data = request.get_json()
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                'success': False,
                'message': 'API Key不能为空'
            })
        
        init_agents(api_key)
        
        return jsonify({
            'success': True,
            'message': 'API Key设置成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'设置失败: {str(e)}'
        })


@app.route('/api/plan', methods=['POST'])
def plan():
    """执行Plan规划"""
    try:
        if not plan_agent:
            return jsonify({
                'success': False,
                'message': '请先设置API Key'
            })
        
        data = request.get_json()
        requirement = data.get('requirement')
        
        if not requirement:
            return jsonify({
                'success': False,
                'message': '需求不能为空'
            })
        
        result = plan_agent.plan(requirement)
        
        return jsonify({
            'success': True,
            'data': result,
            'message': '规划完成'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'规划失败: {str(e)}'
        })


@app.route('/api/build', methods=['POST'])
def build():
    """执行Build构建"""
    try:
        if not build_agent:
            return jsonify({
                'success': False,
                'message': '请先设置API Key'
            })
        
        data = request.get_json()
        plan_data = data.get('plan')
        
        if not plan_data:
            return jsonify({
                'success': False,
                'message': '任务规划数据不能为空'
            })
        
        result = build_agent.build_from_plan(plan_data)
        
        return jsonify({
            'success': True,
            'data': result,
            'message': '构建完成'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'构建失败: {str(e)}'
        })


@app.route('/api/execute_full', methods=['POST'])
def execute_full():
    """执行完整流程: Plan -> Build"""
    try:
        if not plan_agent or not build_agent:
            return jsonify({
                'success': False,
                'message': '请先设置API Key'
            })
        
        data = request.get_json()
        requirement = data.get('requirement')
        
        if not requirement:
            return jsonify({
                'success': False,
                'message': '需求不能为空'
            })
        
        plan_result = plan_agent.plan(requirement)
        
        if plan_result.get("status") != "success":
            return jsonify({
                'success': False,
                'message': '任务规划失败',
                'plan': plan_result
            })
        
        build_result = build_agent.build_from_plan(plan_result)
        
        return jsonify({
            'success': True,
            'plan': plan_result,
            'build': build_result,
            'message': '完整流程执行成功'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'执行失败: {str(e)}'
        })


@app.route('/api/test', methods=['GET'])
def test():
    """测试接口"""
    return jsonify({
        'success': True,
        'message': 'DeepAgent API服务正常运行',
        'version': '1.0.0'
    })


if __name__ == '__main__':
    print("=" * 60)
    print("DeepAgent 服务启动中...")
    print("=" * 60)
    print(f"访问地址: http://localhost:{FLASK_CONFIG['port']}")
    print("=" * 60)
    
    app.run(
        host=FLASK_CONFIG['host'],
        port=FLASK_CONFIG['port'],
        debug=FLASK_CONFIG['debug']
    )
