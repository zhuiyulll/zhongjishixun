#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
验证错题本数据库中的数据
检查数据库中是否真的保存了错题数据
"""

import sqlite3
import json
from datetime import datetime

def check_mistake_database():
    """检查错题本数据库中的数据"""
    db_path = 'mistake_notes.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("=== 检查错题本数据库 ===")
        
        # 检查表是否存在
        cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name IN ('mistake_notes', 'mistake_stats')
        """)
        tables = cursor.fetchall()
        
        print(f"数据库表: {[table[0] for table in tables]}")
        
        # 检查mistake_notes表
        if ('mistake_notes',) in tables:
            cursor.execute("SELECT COUNT(*) FROM mistake_notes")
            notes_count = cursor.fetchone()[0]
            print(f"错题记录总数: {notes_count}")
            
            if notes_count > 0:
                cursor.execute("""
                SELECT id, user_id, subject, title, question_content, 
                       correct_solution, mistake_reason, created_at
                FROM mistake_notes 
                ORDER BY created_at DESC 
                LIMIT 5
                """)
                notes = cursor.fetchall()
                
                print("\n最近5条错题记录:")
                for note in notes:
                    print(f"ID: {note[0]}, 用户ID: {note[1]}, 科目: {note[2]}")
                    print(f"标题: {note[3]}")
                    print(f"创建时间: {note[7]}")
                    print("-" * 50)
            else:
                print("⚠️ 没有找到错题记录")
        else:
            print("❌ mistake_notes表不存在")
        
        # 检查mistake_stats表
        if ('mistake_stats',) in tables:
            cursor.execute("SELECT COUNT(*) FROM mistake_stats")
            stats_count = cursor.fetchone()[0]
            print(f"统计记录总数: {stats_count}")
            
            if stats_count > 0:
                cursor.execute("""
                SELECT user_id, subject, total_count, mastered_count, 
                       last_reviewed_at, updated_at
                FROM mistake_stats 
                ORDER BY updated_at DESC
                """)
                stats = cursor.fetchall()
                
                print("\n统计记录:")
                for stat in stats:
                    print(f"用户ID: {stat[0]}, 科目: {stat[1]}")
                    print(f"总数: {stat[2]}, 已掌握: {stat[3]}")
                    print(f"最后复习: {stat[4]}, 更新时间: {stat[5]}")
                    print("-" * 30)
        else:
            print("❌ mistake_stats表不存在")
        
        conn.close()
        return notes_count if ('mistake_notes',) in tables else 0
        
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")
        return 0

def test_api_directly():
    """直接测试API获取错题数据"""
    import requests
    
    print("\n=== 直接测试API ===")
    
    # 先登录获取token
    login_url = "http://localhost:5003/api/auth/login"
    login_data = {
        "username": "test_user",
        "password": "123456"
    }
    
    try:
        response = requests.post(login_url, json=login_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'success':
                token = result.get('session_token')
                print(f"登录成功，获取token: {token[:20]}...")
                
                # 测试获取错题列表
                notes_url = "http://localhost:5006/api/mistake-notes"
                headers = {
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                }
                
                response = requests.get(notes_url, headers=headers)
                print(f"错题API响应状态: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"API响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
                    
                    if result.get('status') == 'success':
                        data = result.get('data', [])
                        print(f"API返回错题数量: {len(data)}")
                        
                        if data:
                            print("\n错题详情:")
                            for i, note in enumerate(data[:3]):
                                print(f"{i+1}. ID: {note.get('id')}, 科目: {note.get('subject')}")
                                print(f"   标题: {note.get('title', 'N/A')}")
                                print(f"   创建时间: {note.get('created_at', 'N/A')}")
                        else:
                            print("⚠️ API返回空数据")
                    else:
                        print(f"❌ API返回错误: {result.get('message')}")
                else:
                    print(f"❌ API请求失败: {response.text}")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
        else:
            print(f"❌ 登录请求失败: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保服务正在运行")
    except Exception as e:
        print(f"❌ API测试失败: {e}")

if __name__ == "__main__":
    print("开始验证错题本数据...")
    
    # 检查数据库
    db_count = check_mistake_database()
    
    # 测试API
    test_api_directly()
    
    print(f"\n=== 总结 ===")
    print(f"数据库中错题数量: {db_count}")
    if db_count == 0:
        print("❌ 数据库中没有错题数据，需要检查保存逻辑")
    else:
        print("✅ 数据库中有错题数据，需要检查前端显示逻辑")