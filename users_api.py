# 在您的auth服务中添加以下路由

@app.route(r'C:\Users\41718\Desktop\实训重写 (2)\实训重写\frontend\前端\users.db', methods=['GET'])
@jwt_required()
def get_user_profile():
    """获取用户个人信息"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'status': 'error', 'message': '用户不存在'}), 404
    
    return jsonify({
        'status': 'success',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'real_name': user.real_name,
            'phone': user.phone,
            'school': user.school,
            'grade': user.grade,
            'major_subject': user.major_subject,
            'learning_goal': user.learning_goal,
            'bio': user.bio,
            'avatar_url': user.avatar_url,
            'created_at': user.created_at.isoformat() if user.created_at else None
        }
    })

@app.route('/api/auth/update-profile', methods=['PUT'])
@jwt_required()
def update_user_profile():
    """更新用户个人信息"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'status': 'error', 'message': '用户不存在'}), 404
    
    data = request.get_json()
    
    # 更新用户信息
    if 'username' in data:
        # 检查用户名是否已被其他用户使用
        existing_user = User.query.filter(User.username == data['username'], User.id != user_id).first()
        if existing_user:
            return jsonify({'status': 'error', 'message': '用户名已被使用'}), 400
        user.username = data['username']
    
    if 'email' in data:
        # 检查邮箱是否已被其他用户使用
        existing_user = User.query.filter(User.email == data['email'], User.id != user_id).first()
        if existing_user:
            return jsonify({'status': 'error', 'message': '邮箱已被使用'}), 400
        user.email = data['email']
    
    # 更新其他可选字段
    optional_fields = ['real_name', 'phone', 'school', 'grade', 'major_subject', 'learning_goal', 'bio']
    for field in optional_fields:
        if field in data:
            setattr(user, field, data[field] or None)
    
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': '个人信息已更新'
    })

@app.route('/api/auth/upload-avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    """上传用户头像"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'status': 'error', 'message': '用户不存在'}), 404
    
    if 'avatar' not in request.files:
        return jsonify({'status': 'error', 'message': '未选择文件'}), 400
    
    file = request.files['avatar']
    
    if file.filename == '':
        return jsonify({'status': 'error', 'message': '未选择文件'}), 400
    
    if file and allowed_file(file.filename):
        # 生成唯一文件名
        filename = secure_filename(f"{user_id}_{int(time.time())}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'avatars', filename)
        
        # 确保目录存在
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # 保存文件
        file.save(filepath)
        
        # 更新用户头像URL
        user.avatar_url = f"/uploads/avatars/{filename}"
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': '头像上传成功',
            'avatar_url': user.avatar_url
        })
    
    return jsonify({'status': 'error', 'message': '不支持的文件格式'}), 400

@app.route('/api/auth/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """修改用户密码"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'status': 'error', 'message': '用户不存在'}), 404
    
    data = request.get_json()
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    
    if not current_password or not new_password:
        return jsonify({'status': 'error', 'message': '请提供当前密码和新密码'}), 400
    
    # 验证当前密码
    if not bcrypt.check_password_hash(user.password_hash, current_password):
        return jsonify({'status': 'error', 'message': '当前密码错误'}), 400
    
    # 更新密码
    user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'message': '密码修改成功'
    })