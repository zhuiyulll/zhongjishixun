#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查错题本数据库
"""

import sqlite3
import os

def check_database():
    db_path = 'mistake_notes.db'
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("数据库表:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查错题记录
        if any('mistake_notes' in table[0] for table in tables):
            cursor.execute("SELECT COUNT(*) FROM mistake_notes")
            count = cursor.fetchone()[0]
            print(f"错题记录数量: {count}")
            
            if count > 0:
                cursor.execute("SELECT id, user_id, subject, title FROM mistake_notes LIMIT 5")
                notes = cursor.fetchall()
                print("最近的错题记录:")
                for note in notes:
                    print(f"  ID: {note[0]}, 用户ID: {note[1]}, 科目: {note[2]}, 标题: {note[3]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查数据库时出错: {e}")

if __name__ == "__main__":
    check_database()