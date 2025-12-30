from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests
from dotenv import load_dotenv
import base64

# 加载环境变量
load_dotenv()

# 初始化Flask应用
app = Flask(__name__)
# 启用CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# API配置
API_KEY = os.getenv('ARK_API_KEY')
BASE_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

# 定义方法将图片二进制数据转为Base64编码
def encode_image_to_base64(image_data):
    return base64.b64encode(image_data).decode('utf-8')

# 获取图片格式
def get_image_format(filename):
    ext = filename.lower().split('.')[-1]
    if ext in ['jpg', 'jpeg']:
        return 'jpeg'
    elif ext == 'png':
        return 'png'
    elif ext == 'webp':
        return 'webp'
    else:
        return 'jpeg'  # 默认使用jpeg格式

# 从图片中提取文字
def extract_text_from_image(image_data, image_format):
    """调用文字提取服务"""
    try:
        # 将图片转为Base64编码
        base64_image = encode_image_to_base64(image_data)
        
        # 构建请求消息
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/{image_format};base64,{base64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": "请提取图片中的所有文字，保持原始格式和顺序。如果是数学题目，请确保公式和符号准确无误。"
                    }
                ]
            }
        ]
        
        # 调用豆包API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        data = {
            "model": "doubao-seed-1-6-251015",
            "messages": messages
        }
        
        response = requests.post(BASE_URL, headers=headers, json=data)
        response_data = response.json()
        
        if response.status_code != 200:
            raise Exception(f'文字提取API调用失败: {response_data.get("error", {}).get("message", "未知错误")}')
        
        # 获取模型返回的内容
        extracted_text = response_data['choices'][0]['message']['content']
        return extracted_text
        
    except Exception as e:
        raise Exception(f'文字提取失败: {str(e)}')

# 搜索题目解析
def search_question_solution(extracted_text):
    """根据提取的文字搜索题目解析"""
    try:
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的题目解答助手。请根据用户提供的题目内容，提供详细的解题步骤和答案。请按照以下格式回复：\n\n【题目类型】\n数学/物理/化学/语文等\n\n【题目内容】\n简要重述题目\n\n【解题思路】\n分析题目要点\n\n【详细步骤】\n分步骤详细解答\n\n【答案】\n最终答案\n\n【知识点】\n涉及的主要知识点\n\n请确保解答准确、步骤清晰、易于理解。"
            },
            {
                "role": "user",
                "content": f"请解答以下题目：\n\n{extracted_text}"
            }
        ]
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        data = {
            "model": "doubao-seed-1-6-251015",
            "messages": messages
        }
        
        response = requests.post(BASE_URL, headers=headers, json=data)
        response_data = response.json()
        
        if response.status_code != 200:
            raise Exception(f'搜题API调用失败: {response_data.get("error", {}).get("message", "未知错误")}')
        
        # 获取模型返回的内容
        solution = response_data['choices'][0]['message']['content']
        return solution
        
    except Exception as e:
        raise Exception(f'搜题失败: {str(e)}')

# 拍照搜题API端点
@app.route('/api/photo-search', methods=['POST'])
def photo_search():
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({'error': '没有提供图片文件'}), 400
        
        file = request.files['image']
        
        # 检查文件名是否为空
        if file.filename == '':
            return jsonify({'error': '没有选择图片文件'}), 400
        
        # 验证文件类型
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
        if not ('.' in file.filename and 
                file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'error': '不支持的文件格式，请上传图片文件'}), 400
        
        # 验证文件大小（10MB）
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > 10 * 1024 * 1024:
            return jsonify({'error': '文件大小不能超过10MB'}), 400
        
        # 读取图片数据
        image_data = file.read()
        
        # 获取图片格式
        image_format = get_image_format(file.filename)
        
        # 第一步：从图片中提取文字
        print("正在提取图片中的文字...")
        extracted_text = extract_text_from_image(image_data, image_format)
        
        # 第二步：根据提取的文字搜索题目解析
        print("正在搜索题目解析...")
        solution = search_question_solution(extracted_text)
        
        # 返回搜题结果
        return jsonify({
            'success': True,
            'extracted_text': extracted_text,
            'solution': solution,
            'message': '搜题成功'
        })
        
    except Exception as e:
        print(f"搜题过程中出错: {str(e)}")
        return jsonify({
            'error': f'搜题失败: {str(e)}'
        }), 500

# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': '拍照搜题服务运行正常'
    })

# 服务信息端点
@app.route('/api/info', methods=['GET'])
def service_info():
    return jsonify({
        'service': '拍照搜题服务',
        'version': '1.0.0',
        'endpoints': {
            'photo_search': '/api/photo-search (POST)',
            'health_check': '/health (GET)',
            'service_info': '/api/info (GET)'
        }
    })

if __name__ == '__main__':
    print("启动拍照搜题服务...")
    print("服务地址: http://localhost:5009")
    print("API端点: http://localhost:5009/api/photo-search")
    app.run(host='localhost', port=5009, debug=True)