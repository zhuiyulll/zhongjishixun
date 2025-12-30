import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化Flask应用
app = Flask(__name__)
# 启用CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# API配置
API_KEY = os.getenv('ARK_API_KEY')
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

# 生成同类题API端点
@app.route('/api/generate-similar-questions', methods=['POST'])
def generate_similar_questions():
    try:
        # 获取请求体中的数据
        data = request.json
        if not data or 'text' not in data:
            return jsonify({'error': '缺少必要的text字段'}), 400
        
        # 获取原始题目文本
        original_question = data['text']
        
        # 构建豆包API请求消息
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的出题老师，请根据用户提供的题目，生成三道同类题，难度依次递增。确保题目符合教育标准，并且能够有效测试学生的知识掌握程度。按照简单、中等、困难的顺序生成，并为每道题提供答案。请严格按照以下表格格式输出：\n\n| 难度等级 | 题目内容 | 答案 | 知识点考查 |\n|----------|----------|------|------------|\n| 简单 | 题目1内容 | 答案1内容 | 基础知识点 |\n| 中等 | 题目2内容 | 答案2内容 | 进阶知识点 |\n| 困难 | 题目3内容 | 答案3内容 | 综合知识点 |\n\n注意：题目难度要逐步提升，答案要准确详细，知识点考查要明确。"
            },
            {
                "role": "user",
                "content": f"请根据以下题目生成三道同类题，难度依次递增：\n{original_question}\n\n请严格按照表格格式输出，包含难度等级、题目内容、答案和知识点考查四个字段。"
            }
        ]
        
        # 调用豆包API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        payload = {
            "model": "doubao-seed-1-6-251015",
            "messages": messages
        }
        
        response = requests.post(BASE_URL, headers=headers, json=payload)
        response_data = response.json()
        
        if response.status_code != 200:
            return jsonify({
                'error': f'API调用失败: {response_data.get("error", {}).get("message", "未知错误")}'
            }), 500
        
        # 获取生成的题目
        generated_questions = response_data['choices'][0]['message']['content']
        
        # 返回生成的题目
        return jsonify({
            'success': True,
            'generated_questions': generated_questions
        })
        
    except Exception as e:
        return jsonify({
            'error': f'生成题目时出错: {str(e)}'
        }), 500

# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': '题目生成服务运行正常'
    })

if __name__ == '__main__':
    # 运行在不同的端口，避免与其他服务冲突
    app.run(host='localhost', port=5002, debug=True)