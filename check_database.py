#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import os

def check_database():
    """检查错题本数据库"""
    db_path = "backend/mistake_notes.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        print(f"✅ 数据库连接成功: {db_path}")
        print(f"📋 数据库表: {[table[0] for table in tables]}")
        
        # 检查mistake_notes表结构
        if ('mistake_notes',) in tables:
            cursor.execute("PRAGMA table_info(mistake_notes);")
            columns = cursor.fetchall()
            print(f"📝 mistake_notes表结构:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            cursor.execute("SELECT COUNT(*) FROM mistake_notes;")
            count = cursor.fetchone()[0]
            print(f"📝 mistake_notes表记录数: {count}")
            
            if count > 0:
                cursor.execute("SELECT * FROM mistake_notes ORDER BY created_at DESC LIMIT 3;")
                recent = cursor.fetchall()
                print("📋 最近3条错题记录:")
                for record in recent:
                    print(f"  ID: {record[0]}, 用户: {record[1]}, 科目: {record[2]}, 题目: {record[3][:50]}..., 创建时间: {record[7]}")
        else:
            print("❌ mistake_notes表不存在")
        
        # 检查mistake_stats表
        if ('mistake_stats',) in tables:
            cursor.execute("SELECT COUNT(*) FROM mistake_stats;")
            count = cursor.fetchone()[0]
            print(f"📊 mistake_stats表记录数: {count}")
            
            if count > 0:
                cursor.execute("SELECT * FROM mistake_stats;")
                stats = cursor.fetchall()
                print("📊 统计数据:")
                for stat in stats:
                    print(f"  {stat}")
        else:
            print("❌ mistake_stats表不存在")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")

if __name__ == "__main__":
    check_database()