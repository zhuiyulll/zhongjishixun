#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查用户数据库
"""

import sqlite3
import os

def check_users():
    db_path = 'users.db'
    
    if not os.path.exists(db_path):
        print(f"❌ 用户数据库文件不存在: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("用户数据库表:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 查找特定用户
        cursor.execute("SELECT id, username FROM users WHERE username = ?", ('20231120041',))
        user = cursor.fetchone()
        
        if user:
            print(f"✅ 找到用户: ID={user[0]}, 用户名={user[1]}")
            
            # 检查该用户的错题
            mistake_conn = sqlite3.connect('mistake_notes.db')
            mistake_cursor = mistake_conn.cursor()
            mistake_cursor.execute("SELECT COUNT(*) FROM mistake_notes WHERE user_id = ?", (user[0],))
            count = mistake_cursor.fetchone()[0]
            print(f"该用户的错题数量: {count}")
            
            if count > 0:
                mistake_cursor.execute("SELECT id, subject, title FROM mistake_notes WHERE user_id = ? LIMIT 5", (user[0],))
                notes = mistake_cursor.fetchall()
                print("该用户的错题记录:")
                for note in notes:
                    print(f"  ID: {note[0]}, 科目: {note[1]}, 标题: {note[2]}")
            
            mistake_conn.close()
        else:
            print("❌ 未找到用户名为 '20231120041' 的用户")
            
            # 显示所有用户
            cursor.execute("SELECT id, username FROM users LIMIT 10")
            users = cursor.fetchall()
            print("现有用户:")
            for u in users:
                print(f"  ID: {u[0]}, 用户名: {u[1]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查用户数据库时出错: {e}")

if __name__ == "__main__":
    check_users()