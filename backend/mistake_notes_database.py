import sqlite3
import os
from datetime import datetime

class MistakeNotesDatabase:
    def __init__(self, db_path='mistake_notes.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库，创建错题本相关表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建错题表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mistake_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                question_content TEXT NOT NULL,
                question_image_path TEXT,
                mistake_reason TEXT,
                correct_solution TEXT,
                tags TEXT,
                difficulty TEXT DEFAULT '中等',
                status TEXT DEFAULT '已掌握',
                source_type TEXT NOT NULL,
                source_id TEXT,
                error_count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 创建错题统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mistake_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                total_count INTEGER DEFAULT 0,
                mastered_count INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, subject)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_mistake_note(self, user_id, subject, title, question_content, 
                        question_image_path=None, mistake_reason=None, 
                        correct_solution=None, tags=None, difficulty='中等',
                        status='已掌握', source_type='manual', source_id=None):
        """添加错题记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 插入错题记录
            cursor.execute('''
                INSERT INTO mistake_notes 
                (user_id, subject, title, question_content, question_image_path,
                 mistake_reason, correct_solution, tags, difficulty, status,
                 source_type, source_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, subject, title, question_content, question_image_path,
                  mistake_reason, correct_solution, tags, difficulty, status,
                  source_type, source_id))
            
            # 更新统计
            self._update_stats(cursor, user_id, subject)
            
            conn.commit()
            conn.close()
            
            return {'status': 'success', 'message': '错题添加成功'}
            
        except Exception as e:
            return {'status': 'error', 'message': f'添加错题失败: {str(e)}'}
    
    def get_mistake_notes(self, user_id, subject=None, status=None, 
                         search=None, page=1, per_page=10):
        """获取错题列表"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 构建查询条件
            where_conditions = ['user_id = ?']
            params = [user_id]
            
            if subject:
                where_conditions.append('subject = ?')
                params.append(subject)
            
            if status:
                where_conditions.append('status = ?')
                params.append(status)
            
            if search:
                where_conditions.append('(title LIKE ? OR question_content LIKE ? OR tags LIKE ?)')
                search_param = f'%{search}%'
                params.extend([search_param, search_param, search_param])
            
            where_clause = ' AND '.join(where_conditions)
            
            # 获取总数
            cursor.execute(f'SELECT COUNT(*) FROM mistake_notes WHERE {where_clause}', params)
            total_count = cursor.fetchone()[0]
            
            # 分页查询
            offset = (page - 1) * per_page
            cursor.execute(f'''
                SELECT id, subject, title, question_content, mistake_reason,
                       correct_solution, tags, difficulty, status, source_type,
                       error_count, created_at, updated_at
                FROM mistake_notes 
                WHERE {where_clause}
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            ''', params + [per_page, offset])
            
            notes = cursor.fetchall()
            conn.close()
            
            # 转换为字典格式
            notes_list = []
            for note in notes:
                notes_list.append({
                    'id': note[0],
                    'subject': note[1],
                    'title': note[2],
                    'question_content': note[3],
                    'mistake_reason': note[4],
                    'correct_solution': note[5],
                    'tags': note[6],
                    'difficulty': note[7],
                    'status': note[8],
                    'source_type': note[9],
                    'error_count': note[10],
                    'created_at': note[11],
                    'updated_at': note[12]
                })
            
            return {
                'status': 'success',
                'data': notes_list,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': total_count,
                    'pages': (total_count + per_page - 1) // per_page
                }
            }
            
        except Exception as e:
            return {'status': 'error', 'message': f'获取错题列表失败: {str(e)}'}
    
    def get_mistake_note(self, note_id, user_id):
        """获取单个错题详情"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, subject, title, question_content, question_image_path,
                       mistake_reason, correct_solution, tags, difficulty, status,
                       source_type, source_id, error_count, created_at, updated_at
                FROM mistake_notes 
                WHERE id = ? AND user_id = ?
            ''', (note_id, user_id))
            
            note = cursor.fetchone()
            conn.close()
            
            if note:
                return {
                    'status': 'success',
                    'data': {
                        'id': note[0],
                        'subject': note[1],
                        'title': note[2],
                        'question_content': note[3],
                        'question_image_path': note[4],
                        'mistake_reason': note[5],
                        'correct_solution': note[6],
                        'tags': note[7],
                        'difficulty': note[8],
                        'status': note[9],
                        'source_type': note[10],
                        'source_id': note[11],
                        'error_count': note[12],
                        'created_at': note[13],
                        'updated_at': note[14]
                    }
                }
            else:
                return {'status': 'error', 'message': '错题不存在'}
                
        except Exception as e:
            return {'status': 'error', 'message': f'获取错题详情失败: {str(e)}'}
    
    def update_mistake_note(self, note_id, user_id, **kwargs):
        """更新错题记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 构建更新字段
            update_fields = []
            params = []
            
            for field, value in kwargs.items():
                if field in ['subject', 'title', 'question_content', 'mistake_reason',
                           'correct_solution', 'tags', 'difficulty', 'status']:
                    update_fields.append(f'{field} = ?')
                    params.append(value)
            
            if not update_fields:
                return {'status': 'error', 'message': '没有要更新的字段'}
            
            update_fields.append('updated_at = CURRENT_TIMESTAMP')
            params.extend([note_id, user_id])
            
            cursor.execute(f'''
                UPDATE mistake_notes 
                SET {', '.join(update_fields)}
                WHERE id = ? AND user_id = ?
            ''', params)
            
            if cursor.rowcount > 0:
                # 更新统计
                cursor.execute('SELECT subject FROM mistake_notes WHERE id = ? AND user_id = ?', (note_id, user_id))
                subject = cursor.fetchone()[0]
                self._update_stats(cursor, user_id, subject)
                
                conn.commit()
                conn.close()
                return {'status': 'success', 'message': '错题更新成功'}
            else:
                conn.close()
                return {'status': 'error', 'message': '错题不存在或无权限修改'}
                
        except Exception as e:
            return {'status': 'error', 'message': f'更新错题失败: {str(e)}'}
    
    def delete_mistake_note(self, note_id, user_id):
        """删除错题记录"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 获取科目信息用于更新统计
            cursor.execute('SELECT subject FROM mistake_notes WHERE id = ? AND user_id = ?', (note_id, user_id))
            subject_result = cursor.fetchone()
            
            # 删除错题
            cursor.execute('DELETE FROM mistake_notes WHERE id = ? AND user_id = ?', (note_id, user_id))
            
            if cursor.rowcount > 0 and subject_result:
                # 更新统计
                self._update_stats(cursor, user_id, subject_result[0])
                
                conn.commit()
                conn.close()
                return {'status': 'success', 'message': '错题删除成功'}
            else:
                conn.close()
                return {'status': 'error', 'message': '错题不存在或无权限删除'}
                
        except Exception as e:
            return {'status': 'error', 'message': f'删除错题失败: {str(e)}'}
    
    def get_mistake_stats(self, user_id):
        """获取错题统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 总体统计
            cursor.execute('''
                SELECT COUNT(*) as total,
                       SUM(CASE WHEN status = '已掌握' THEN 1 ELSE 0 END) as mastered,
                       COUNT(DISTINCT subject) as subject_count
                FROM mistake_notes WHERE user_id = ?
            ''', (user_id,))
            
            overall_stats = cursor.fetchone()
            
            # 各科目统计
            cursor.execute('''
                SELECT subject, COUNT(*) as total,
                       SUM(CASE WHEN status = '已掌握' THEN 1 ELSE 0 END) as mastered
                FROM mistake_notes 
                WHERE user_id = ?
                GROUP BY subject
                ORDER BY total DESC
            ''', (user_id,))
            
            subject_stats = cursor.fetchall()
            conn.close()
            
            return {
                'status': 'success',
                'data': {
                    'total': overall_stats[0],
                    'mastered': overall_stats[1],
                    'subject_count': overall_stats[2],
                    'subjects': [
                        {
                            'subject': stat[0],
                            'total': stat[1],
                            'mastered': stat[2]
                        } for stat in subject_stats
                    ]
                }
            }
            
        except Exception as e:
            return {'status': 'error', 'message': f'获取统计信息失败: {str(e)}'}
    
    def _update_stats(self, cursor, user_id, subject):
        """更新错题统计"""
        cursor.execute('''
            INSERT OR REPLACE INTO mistake_stats (user_id, subject, total_count, mastered_count, last_updated)
            SELECT ?, 
                   ?,
                   COUNT(*),
                   SUM(CASE WHEN status = '已掌握' THEN 1 ELSE 0 END),
                   CURRENT_TIMESTAMP
            FROM mistake_notes 
            WHERE user_id = ? AND subject = ?
        ''', (user_id, subject, user_id, subject))

# 创建全局数据库实例
mistake_db = MistakeNotesDatabase()