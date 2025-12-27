import sqlite3
import hashlib
import os
from datetime import datetime


class UserDatabase:
    def __init__(self, db_path='users.db'):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """初始化数据库，创建用户表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')

        # 创建会话表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # 创建用户资料表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                real_name TEXT,
                phone TEXT,
                school TEXT,
                grade TEXT,
                major_subject TEXT,
                learning_goal TEXT,
                bio TEXT,
                avatar_url TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        conn.commit()
        conn.close()

    def hash_password(self, password):
        """密码哈希处理"""
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, email, password):
        """用户注册"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 检查用户名是否已存在
            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if cursor.fetchone():
                return {'status': 'error', 'message': '用户名已存在'}

            # 检查邮箱是否已存在
            cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
            if cursor.fetchone():
                return {'status': 'error', 'message': '邮箱已被注册'}

            # 插入新用户
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))

            # 获取新用户的ID
            user_id = cursor.lastrowid

            # 创建用户资料记录
            cursor.execute('''
                INSERT INTO user_profiles (user_id) VALUES (?)
            ''', (user_id,))

            conn.commit()
            conn.close()

            return {'status': 'success', 'message': '注册成功'}

        except Exception as e:
            return {'status': 'error', 'message': f'注册失败: {str(e)}'}

    def authenticate_user(self, username, password):
        """用户认证"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            password_hash = self.hash_password(password)

            # 查询用户（支持用户名或邮箱登录）
            cursor.execute('''
                SELECT id, username, email FROM users 
                WHERE (username = ? OR email = ?) AND password_hash = ? AND is_active = 1
            ''', (username, username, password_hash))

            user = cursor.fetchone()

            if user:
                # 更新最后登录时间
                cursor.execute('''
                    UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
                ''', (user[0],))

                conn.commit()
                conn.close()

                # 生成会话令牌
                session_token = self.generate_session_token(user[0])

                return {
                    'status': 'success',
                    'user': {
                        'id': user[0],
                        'username': user[1],
                        'email': user[2]
                    },
                    'session_token': session_token
                }
            else:
                conn.close()
                return {'status': 'error', 'message': '用户名或密码错误'}

        except Exception as e:
            return {'status': 'error', 'message': f'登录失败: {str(e)}'}

    def generate_session_token(self, user_id):
        """生成会话令牌"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 生成唯一令牌
            session_token = hashlib.sha256(f"{user_id}{datetime.now().isoformat()}".encode()).hexdigest()

            # 设置过期时间（24小时）
            expires_at = datetime.now().timestamp() + 24 * 3600

            # 插入会话记录
            cursor.execute('''
                INSERT INTO sessions (user_id, session_token, expires_at)
                VALUES (?, ?, ?)
            ''', (user_id, session_token, expires_at))

            conn.commit()
            conn.close()

            return session_token

        except Exception as e:
            print(f"生成会话令牌失败: {str(e)}")
            return None

    def validate_session(self, session_token):
        """验证会话令牌"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 查询有效会话
            cursor.execute('''
                SELECT s.user_id, u.username, u.email 
                FROM sessions s
                JOIN users u ON s.user_id = u.id
                WHERE s.session_token = ? AND s.expires_at > ? AND s.is_active = 1 AND u.is_active = 1
            ''', (session_token, datetime.now().timestamp()))

            session = cursor.fetchone()
            conn.close()

            if session:
                return {
                    'status': 'success',
                    'user': {
                        'id': session[0],
                        'username': session[1],
                        'email': session[2]
                    }
                }
            else:
                return {'status': 'error', 'message': '会话已过期或无效'}

        except Exception as e:
            return {'status': 'error', 'message': f'会话验证失败: {str(e)}'}

    def logout_user(self, session_token):
        """用户登出"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 标记会话为无效
            cursor.execute('''
                UPDATE sessions SET is_active = 0 WHERE session_token = ?
            ''', (session_token,))

            conn.commit()
            conn.close()

            return {'status': 'success', 'message': '退出登录成功'}

        except Exception as e:
            return {'status': 'error', 'message': f'退出登录失败: {str(e)}'}

    def get_user_profile(self, user_id):
        """获取用户详细信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 查询用户基本信息和扩展信息
            cursor.execute('''
                SELECT 
                    u.id, u.username, u.email, u.created_at,
                    p.real_name, p.phone, p.school, p.grade, 
                    p.major_subject, p.learning_goal, p.bio, p.avatar_url
                FROM users u
                LEFT JOIN user_profiles p ON u.id = p.user_id
                WHERE u.id = ? AND u.is_active = 1
            ''', (user_id,))

            user = cursor.fetchone()
            conn.close()

            if user:
                return {
                    'status': 'success',
                    'user': {
                        'id': user[0],
                        'username': user[1],
                        'email': user[2],
                        'created_at': user[3],
                        'real_name': user[4],
                        'phone': user[5],
                        'school': user[6],
                        'grade': user[7],
                        'major_subject': user[8],
                        'learning_goal': user[9],
                        'bio': user[10],
                        'avatar_url': user[11]
                    }
                }
            else:
                return {'status': 'error', 'message': '用户不存在'}

        except Exception as e:
            return {'status': 'error', 'message': f'获取用户信息失败: {str(e)}'}

    def update_user_profile(self, user_id, profile_data):
        """更新用户信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 检查用户名是否已存在（如果修改了用户名）
            if 'username' in profile_data and profile_data['username']:
                cursor.execute('SELECT id FROM users WHERE username = ? AND id != ?',
                               (profile_data['username'], user_id))
                if cursor.fetchone():
                    return {'status': 'error', 'message': '用户名已存在'}

            # 检查邮箱是否已存在（如果修改了邮箱）
            if 'email' in profile_data and profile_data['email']:
                cursor.execute('SELECT id FROM users WHERE email = ? AND id != ?',
                               (profile_data['email'], user_id))
                if cursor.fetchone():
                    return {'status': 'error', 'message': '邮箱已被使用'}

            # 更新用户基本信息
            update_fields = []
            update_values = []

            if 'username' in profile_data:
                update_fields.append('username = ?')
                update_values.append(profile_data['username'])

            if 'email' in profile_data:
                update_fields.append('email = ?')
                update_values.append(profile_data['email'])

            if update_fields:
                update_values.append(user_id)
                cursor.execute(f'''
                    UPDATE users SET {', '.join(update_fields)} WHERE id = ?
                ''', tuple(update_values))

            # 检查并创建用户资料记录
            cursor.execute('SELECT user_id FROM user_profiles WHERE user_id = ?', (user_id,))
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO user_profiles (user_id) VALUES (?)
                ''', (user_id,))

            # 更新用户扩展信息
            profile_fields = [
                'real_name', 'phone', 'school', 'grade',
                'major_subject', 'learning_goal', 'bio'
            ]

            profile_update_fields = []
            profile_update_values = []

            for field in profile_fields:
                if field in profile_data:
                    profile_update_fields.append(f'{field} = ?')
                    profile_update_values.append(profile_data[field])

            if profile_update_fields:
                profile_update_values.append(user_id)
                cursor.execute(f'''
                    UPDATE user_profiles SET {', '.join(profile_update_fields)} WHERE user_id = ?
                ''', tuple(profile_update_values))

            conn.commit()
            conn.close()

            return {'status': 'success', 'message': '用户信息更新成功'}

        except Exception as e:
            return {'status': 'error', 'message': f'更新用户信息失败: {str(e)}'}

    def change_password(self, user_id, current_password, new_password):
        """修改密码"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 验证当前密码
            current_password_hash = self.hash_password(current_password)
            cursor.execute('SELECT id FROM users WHERE id = ? AND password_hash = ?',
                           (user_id, current_password_hash))

            if not cursor.fetchone():
                return {'status': 'error', 'message': '当前密码错误'}

            # 更新密码
            new_password_hash = self.hash_password(new_password)
            cursor.execute('''
                UPDATE users SET password_hash = ? WHERE id = ?
            ''', (new_password_hash, user_id))

            conn.commit()
            conn.close()

            return {'status': 'success', 'message': '密码修改成功'}

        except Exception as e:
            return {'status': 'error', 'message': f'修改密码失败: {str(e)}'}

    def update_avatar(self, user_id, avatar_url):
        """更新用户头像"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 检查用户资料记录是否存在
            cursor.execute('SELECT user_id FROM user_profiles WHERE user_id = ?', (user_id,))
            if not cursor.fetchone():
                cursor.execute('INSERT INTO user_profiles (user_id) VALUES (?)', (user_id,))

            # 更新头像URL
            cursor.execute('''
                UPDATE user_profiles SET avatar_url = ? WHERE user_id = ?
            ''', (avatar_url, user_id))

            conn.commit()
            conn.close()

            return {'status': 'success', 'message': '头像更新成功'}

        except Exception as e:
            return {'status': 'error', 'message': f'更新头像失败: {str(e)}'}

    def get_user_stats(self, user_id):
        """获取用户统计信息（作业批改次数、错题数量等）"""
        try:
            # 这里返回模拟数据，实际项目中应该从相关服务获取
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 获取错题数量（从user_profiles表中）
            cursor.execute('SELECT COUNT(*) FROM user_profiles WHERE user_id = ?', (user_id,))
            stats = cursor.fetchone()

            conn.close()

            return {
                'status': 'success',
                'stats': {
                    'total_searches': 42,
                    'total_corrections': 18,
                    'total_mistakes': stats[0] if stats else 0,
                    'study_days': 30
                }
            }
        except Exception as e:
            return {'status': 'error', 'message': f'获取统计信息失败: {str(e)}'}


# 创建全局数据库实例
user_db = UserDatabase()