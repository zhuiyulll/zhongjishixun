from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from user_database import user_db
from datetime import datetime

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})


# 用户注册API
@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()

        # 验证必填字段
        if not data or not all(k in data for k in ['username', 'email', 'password']):
            return jsonify({
                'status': 'error',
                'message': '缺少必填字段：用户名、邮箱、密码'
            }), 400

        username = data['username'].strip()
        email = data['email'].strip()
        password = data['password']

        # 基本验证
        if len(username) < 3:
            return jsonify({
                'status': 'error',
                'message': '用户名长度至少为3个字符'
            }), 400

        if len(password) < 6:
            return jsonify({
                'status': 'error',
                'message': '密码长度至少为6个字符'
            }), 400

        # 简单邮箱验证
        if '@' not in email or '.' not in email:
            return jsonify({
                'status': 'error',
                'message': '请输入有效的邮箱地址'
            }), 400

        # 注册用户
        result = user_db.register_user(username, email, password)

        if result['status'] == 'success':
            return jsonify(result), 201
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'注册失败: {str(e)}'
        }), 500


# 用户登录API
@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()

        # 验证必填字段
        if not data or not all(k in data for k in ['username', 'password']):
            return jsonify({
                'status': 'error',
                'message': '缺少必填字段：用户名、密码'
            }), 400

        username = data['username'].strip()
        password = data['password']

        # 用户认证
        result = user_db.authenticate_user(username, password)

        if result['status'] == 'success':
            return jsonify(result), 200
        else:
            return jsonify(result), 401

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'登录失败: {str(e)}'
        }), 500


# 验证会话API
@app.route('/api/auth/validate', methods=['POST'])
def validate_session():
    try:
        data = request.get_json()

        if not data or 'session_token' not in data:
            return jsonify({
                'status': 'error',
                'message': '缺少会话令牌'
            }), 400

        session_token = data['session_token']
        result = user_db.validate_session(session_token)

        if result['status'] == 'success':
            return jsonify(result), 200
        else:
            return jsonify(result), 401

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'会话验证失败: {str(e)}'
        }), 500


# 用户登出API
@app.route('/api/auth/logout', methods=['POST'])
def logout():
    try:
        data = request.get_json()

        if not data or 'session_token' not in data:
            return jsonify({
                'status': 'error',
                'message': '缺少会话令牌'
            }), 400

        session_token = data['session_token']
        result = user_db.logout_user(session_token)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'登出失败: {str(e)}'
        }), 500


# 获取用户信息API
@app.route('/api/auth/user-profile', methods=['POST'])
def get_user_profile():
    try:
        data = request.get_json()

        if not data or 'session_token' not in data:
            return jsonify({
                'status': 'error',
                'message': '缺少会话令牌'
            }), 400

        session_token = data['session_token']
        result = user_db.validate_session(session_token)

        if result['status'] == 'success':
            # 获取完整的用户信息
            user_info = user_db.get_user_profile(result['user']['id'])
            if user_info['status'] == 'success':
                return jsonify(user_info), 200
            else:
                return jsonify(user_info), 404
        else:
            return jsonify(result), 401

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取用户信息失败: {str(e)}'
        }), 500


# 更新用户信息API
@app.route('/api/auth/update-profile', methods=['PUT'])
def update_user_profile():
    try:
        data = request.get_json()

        if not data or 'session_token' not in data:
            return jsonify({
                'status': 'error',
                'message': '缺少会话令牌'
            }), 400

        session_token = data['session_token']

        # 验证会话
        validation_result = user_db.validate_session(session_token)
        if validation_result['status'] != 'success':
            return jsonify(validation_result), 401

        user_id = validation_result['user']['id']

        # 更新用户信息
        result = user_db.update_user_profile(user_id, data)

        if result['status'] == 'success':
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'更新用户信息失败: {str(e)}'
        }), 500


# 修改密码API
@app.route('/api/auth/change-password', methods=['POST'])
def change_password():
    try:
        data = request.get_json()

        if not data or 'session_token' not in data:
            return jsonify({
                'status': 'error',
                'message': '缺少会话令牌'
            }), 400

        session_token = data['session_token']

        # 验证会话
        validation_result = user_db.validate_session(session_token)
        if validation_result['status'] != 'success':
            return jsonify(validation_result), 401

        user_id = validation_result['user']['id']

        # 检查必填字段
        if 'current_password' not in data or 'new_password' not in data:
            return jsonify({
                'status': 'error',
                'message': '请提供当前密码和新密码'
            }), 400

        # 修改密码
        result = user_db.change_password(user_id, data['current_password'], data['new_password'])

        if result['status'] == 'success':
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'修改密码失败: {str(e)}'
        }), 500


# 上传头像API
@app.route('/api/auth/upload-avatar', methods=['POST'])
def upload_avatar():
    try:
        session_token = request.headers.get('Authorization')
        if not session_token:
            return jsonify({
                'status': 'error',
                'message': '缺少认证令牌'
            }), 401

        # 移除Bearer前缀
        if session_token.startswith('Bearer '):
            session_token = session_token[7:]

        # 验证会话
        validation_result = user_db.validate_session(session_token)
        if validation_result['status'] != 'success':
            return jsonify(validation_result), 401

        user_id = validation_result['user']['id']

        # 检查文件
        if 'avatar' not in request.files:
            return jsonify({
                'status': 'error',
                'message': '未找到头像文件'
            }), 400

        avatar_file = request.files['avatar']

        # 保存头像（简化版，实际项目中应该上传到云存储或本地文件系统）
        # 这里我们只模拟保存文件路径
        filename = f"avatar_{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"

        # 在实际项目中，这里应该保存文件到服务器
        # avatar_file.save(os.path.join('avatars', filename))

        # 模拟的URL
        avatar_url = f"https://picsum.photos/id/{user_id % 100}/200/200"

        # 更新数据库中的头像URL
        result = user_db.update_avatar(user_id, avatar_url)

        if result['status'] == 'success':
            return jsonify({
                'status': 'success',
                'message': '头像上传成功',
                'avatar_url': avatar_url
            }), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'头像上传失败: {str(e)}'
        }), 500


# 健康检查端点
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'ok',
        'message': '用户认证服务运行正常'
    })


if __name__ == '__main__':
    # 确保数据库文件在backend目录下
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app.run(host='0.0.0.0', port=5003, debug=True)