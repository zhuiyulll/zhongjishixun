from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests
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

# 批改作业API端点
@app.route('/api/correct-homework', methods=['POST'])
def correct_homework():
    try:
        # 获取请求体中的数据
        data = request.json
        if not data or 'text' not in data:
            return jsonify({'error': '缺少必要的text字段'}), 400
        
        # 获取需要批改的文本
        homework_text = data['text']
        
        # 构建豆包API请求消息
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的老师，请仔细批改学生的作业。请按照以下要求进行批改：\n1. 首先检查题目中是否明确标注了具体分值，如果有，请优先采用该分值进行评分；如果没有，则默认按照10分制评分。\n2. 根据题目要求和分值，划分相应的得分点，并确保得分点与评分标准一一对应。\n3. 对于每个得分点，详细分析学生答案是否满足要求，并给出该得分点的得分情况及扣分理由。\n4. 最后给出总分和总体评价。\n5. 请严格按照以下表格格式输出批改结果：\n\n| 得分点 | 得分点描述 | 满分 | 得分 | 评分理由 |\n|------|--------|------|------|----------|\n| 得分点1 | 得分点描述 | 10分 | 8分 | 具体扣分理由说明 |\n| 得分点2 | 得分点描述 | 10分 | 10分 | 完全正确，无扣分 |\n| 得分点3 | 得分点描述 | 10分 | 6分 | 具体错误分析 |\n\n**总分：XX/XX分**\n\n**总体评价：**\n对整个作业的总体评价和改进建议。"
            },
            {
                "role": "user",
                "content": f"请批改以下作业：\n{homework_text}"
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
        
        # 获取批改结果
        correction_result = response_data['choices'][0]['message']['content']
        
        # 返回批改结果
        return jsonify({
            'success': True,
            'correction_result': correction_result
        })
        
    except Exception as e:
        return jsonify({
            'error': f'处理作业时出错: {str(e)}'
        }), 500

# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': '批改服务运行正常'
    })

if __name__ == '__main__':
    # 运行在不同的端口，避免与文字提取服务冲突
    app.run(host='localhost', port=5001, debug=True)