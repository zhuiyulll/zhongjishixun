#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
错题本服务
提供错题的增删改查功能，与用户认证系统集成
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from datetime import datetime
import traceback
from user_database import user_db
from mistake_notes_database import mistake_db

app = Flask(__name__)
CORS(app, supports_credentials=True)

# 配置
UPLOAD_FOLDER = 'uploads/mistakes'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def validate_session():
    """验证用户会话"""
    session_token = request.headers.get('Authorization')
    if not session_token or not session_token.startswith('Bearer '):
        return None
    
    session_token = session_token[7:]  # 移除 'Bearer ' 前缀
    result = user_db.validate_session(session_token)
    
    if result['status'] == 'success':
        return result['user']
    return None

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'success',
        'message': '错题本服务运行正常',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/auth/check-login', methods=['GET'])
def check_login():
    """检查用户登录状态"""
    user = validate_session()
    if user:
        return jsonify({
            'status': 'success',
            'message': '用户已登录',
            'user': user
        })
    else:
        return jsonify({
            'status': 'error',
            'message': '用户未登录或会话已过期'
        }), 401

@app.route('/api/mistake-notes', methods=['GET'])
def get_mistake_notes():
    """获取错题列表"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        # 获取查询参数
        subject = request.args.get('subject', '')
        status = request.args.get('status', '')
        search = request.args.get('search', '')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # 调用数据库方法
        result = mistake_db.get_mistake_notes(
            user_id=user['id'],
            subject=subject if subject else None,
            status=status if status else None,
            search=search if search else None,
            page=page,
            per_page=per_page
        )
        
        return jsonify(result)
        
    except Exception as e:
        print(f"获取错题列表失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '获取错题列表失败'}), 500

@app.route('/api/mistake-notes/<int:note_id>', methods=['GET'])
def get_mistake_note(note_id):
    """获取单个错题详情"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        result = mistake_db.get_mistake_note(note_id, user['id'])
        
        if result['status'] == 'success':
            return jsonify(result)
        else:
            return jsonify(result), 404
            
    except Exception as e:
        print(f"获取错题详情失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '获取错题详情失败'}), 500

@app.route('/api/mistake-notes', methods=['POST'])
def add_mistake_note():
    """添加错题记录"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['subject', 'title', 'question_content']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'status': 'error', 'message': f'缺少必填字段: {field}'}), 400
        
        # 调用数据库方法
        result = mistake_db.add_mistake_note(
            user_id=user['id'],
            subject=data['subject'],
            title=data['title'],
            question_content=data['question_content'],
            question_image_path=data.get('question_image_path'),
            mistake_reason=data.get('mistake_reason'),
            correct_solution=data.get('correct_solution'),
            tags=data.get('tags'),
            difficulty=data.get('difficulty', '中等'),
            status=data.get('status', '已掌握'),
            source_type=data.get('source_type', 'manual'),
            source_id=data.get('source_id')
        )
        
        return jsonify(result)
        
    except Exception as e:
        print(f"添加错题失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '添加错题失败'}), 500

@app.route('/api/mistake-notes/<int:note_id>', methods=['PUT'])
def update_mistake_note(note_id):
    """更新错题记录"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        data = request.get_json()
        
        # 调用数据库方法
        result = mistake_db.update_mistake_note(note_id, user['id'], **data)
        
        if result['status'] == 'success':
            return jsonify(result)
        else:
            return jsonify(result), 404
            
    except Exception as e:
        print(f"更新错题失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '更新错题失败'}), 500

@app.route('/api/mistake-notes/<int:note_id>', methods=['DELETE'])
def delete_mistake_note(note_id):
    """删除错题记录"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        result = mistake_db.delete_mistake_note(note_id, user['id'])
        
        if result['status'] == 'success':
            return jsonify(result)
        else:
            return jsonify(result), 404
            
    except Exception as e:
        print(f"删除错题失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '删除错题失败'}), 500

@app.route('/api/mistake-notes/stats', methods=['GET'])
def get_mistake_stats():
    """获取错题统计信息"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        result = mistake_db.get_mistake_stats(user['id'])
        return jsonify(result)
        
    except Exception as e:
        print(f"获取统计信息失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '获取统计信息失败'}), 500

@app.route('/api/mistake-notes/upload-image', methods=['POST'])
def upload_mistake_image():
    """上传错题图片"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        if 'image' not in request.files:
            return jsonify({'status': 'error', 'message': '没有图片文件'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'status': 'error', 'message': '没有选择文件'}), 400
        
        # 生成唯一文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{user['id']}_{timestamp}_{file.filename}"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        
        # 保存文件
        file.save(file_path)
        
        return jsonify({
            'status': 'success',
            'message': '图片上传成功',
            'image_path': file_path
        })
        
    except Exception as e:
        print(f"上传图片失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '上传图片失败'}), 500

@app.route('/api/mistake-notes/image/<filename>', methods=['GET'])
def get_mistake_image(filename):
    """获取错题图片"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        # 安全检查：确保文件名包含用户ID
        if not filename.startswith(f"{user['id']}_"):
            return jsonify({'status': 'error', 'message': '无权访问此图片'}), 403
        
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path)
        else:
            return jsonify({'status': 'error', 'message': '图片不存在'}), 404
            
    except Exception as e:
        print(f"获取图片失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '获取图片失败'}), 500

@app.route('/api/mistake-notes/from-correction', methods=['POST'])
def add_mistake_from_correction():
    """从作业批改结果添加错题"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['subject', 'question_content', 'correction_result']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'status': 'error', 'message': f'缺少必填字段: {field}'}), 400
        
        # 从批改结果中提取信息
        correction_result = data['correction_result']
        
        result = mistake_db.add_mistake_note(
            user_id=user['id'],
            subject=data['subject'],
            title=data.get('title', f'{data["subject"]}错题'),
            question_content=data['question_content'],
            question_image_path=data.get('question_image_path'),
            mistake_reason=correction_result.get('error_analysis'),
            correct_solution=correction_result.get('corrected_answer'),
            tags=data.get('tags'),
            difficulty=data.get('difficulty', '中等'),
            status='已掌握',
            source_type='correction',
            source_id=data.get('correction_id')
        )
        
        return jsonify(result)
        
    except Exception as e:
        print(f"从批改结果添加错题失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '添加错题失败'}), 500

@app.route('/api/mistake-notes/from-photo-search', methods=['POST'])
def add_mistake_from_photo_search():
    """从拍照搜题结果添加错题"""
    user = validate_session()
    if not user:
        return jsonify({'status': 'error', 'message': '请先登录'}), 401
    
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['subject', 'question_content', 'search_result']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'status': 'error', 'message': f'缺少必填字段: {field}'}), 400
        
        # 从搜题结果中提取信息
        search_result = data['search_result']
        
        result = mistake_db.add_mistake_note(
            user_id=user['id'],
            subject=data['subject'],
            title=data.get('title', f'{data["subject"]}错题'),
            question_content=data['question_content'],
            question_image_path=data.get('question_image_path'),
            mistake_reason=data.get('mistake_reason'),
            correct_solution=search_result.get('solution'),
            tags=data.get('tags'),
            difficulty=data.get('difficulty', '中等'),
            status='已掌握',
            source_type='photo_search',
            source_id=data.get('search_id')
        )
        
        return jsonify(result)
        
    except Exception as e:
        print(f"从搜题结果添加错题失败: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': '添加错题失败'}), 500

if __name__ == '__main__':
    print("========================================")
    print("    错题本服务启动中...")
    print("========================================")
    print("服务地址: http://localhost:5010")
    print("API文档:")
    print("- GET  /api/health - 健康检查")
    print("- GET  /api/auth/check-login - 检查登录状态")
    print("- GET  /api/mistake-notes - 获取错题列表")
    print("- GET  /api/mistake-notes/<id> - 获取错题详情")
    print("- POST /api/mistake-notes - 添加错题")
    print("- PUT  /api/mistake-notes/<id> - 更新错题")
    print("- DELETE /api/mistake-notes/<id> - 删除错题")
    print("- GET  /api/mistake-notes/stats - 获取统计信息")
    print("- POST /api/mistake-notes/upload-image - 上传图片")
    print("- POST /api/mistake-notes/from-correction - 从批改添加错题")
    print("- POST /api/mistake-notes/from-photo-search - 从搜题添加错题")
    print("========================================")
    
    app.run(host='localhost', port=5010, debug=True)