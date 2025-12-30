# 标准库导入
import os
import base64

# 第三方库导入
from flask import Flask, request, jsonify
from flask_cors import CORS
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

# 图片文字提取API端点
@app.route('/api/extract-text', methods=['POST'])
def extract_text_from_image():
    try:
        # 检查是否有文件上传
        if 'image' not in request.files:
            return jsonify({'error': '没有提供图片文件'}), 400
        
        file = request.files['image']
        
        # 检查文件名是否为空
        if file.filename == '':
            return jsonify({'error': '没有选择图片文件'}), 400
        
        # 读取图片数据
        image_data = file.read()
        
        # 获取图片格式
        image_format = get_image_format(file.filename)
        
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
                        "text": "请提取图片中的所有文字，保持原始格式和顺序。"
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
            return jsonify({
                'error': f'API调用失败: {response_data.get("error", {}).get("message", "未知错误")}'
            }), 500
        
        # 获取模型返回的内容
        extracted_text = response_data['choices'][0]['message']['content']
        
        # 返回提取的文字
        return jsonify({
            'success': True,
            'extracted_text': extracted_text
        })
        
    except Exception as e:
        return jsonify({
            'error': f'处理图片时出错: {str(e)}'
        }), 500

# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': '服务运行正常'
    })

if __name__ == '__main__':
    # 在生产环境中应该使用Gunicorn或uWSGI等WSGI服务器
    # 这里为了测试方便，直接使用Flask的开发服务器
    app.run(host='localhost', port=5000, debug=True)