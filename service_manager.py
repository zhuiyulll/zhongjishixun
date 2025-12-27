#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能作业批改系统 - 后台服务管理器
支持在后台持续运行所有服务
"""

import subprocess
import time
import os
import signal
import sys
from pathlib import Path

class ServiceManager:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend" / "前端"
        self.processes = {}
        self.log_files = {}
        
    def setup_logging(self):
        """设置日志文件"""
        logs_dir = self.project_root / "logs"
        logs_dir.mkdir(exist_ok=True)
        
        self.log_files = {
            'auth_service': logs_dir / "auth_service.log",
            'text_service': logs_dir / "text_service.log",
            'correction_service': logs_dir / "correction_service.log", 
            'question_service': logs_dir / "question_service.log",
            'photo_search_service': logs_dir / "photo_search_service.log",
            'mistake_notes_service': logs_dir / "mistake_notes_service.log",
            'frontend_service': logs_dir / "frontend_service.log"
        }
    
    def start_service(self, name, command, working_dir):
        """启动单个服务"""
        print(f"启动 {name}...")
        
        # 打开日志文件
        log_file = open(self.log_files[name], 'w', encoding='utf-8')
        
        # 启动进程
        process = subprocess.Popen(
            command,
            cwd=working_dir,
            stdout=log_file,
            stderr=subprocess.STDOUT,
            shell=True
        )
        
        self.processes[name] = {
            'process': process,
            'log_file': log_file
        }
        
        print(f"✅ {name} 已启动 (PID: {process.pid})")
        return process
    
    def start_all_services(self):
        """启动所有服务"""
        print("========================================")
        print("   智能作业批改系统 - 后台服务管理器")
        print("========================================")
        print()
        
        self.setup_logging()
        
        services = [
            {
                'name': 'auth_service',
                'command': 'python user_auth_service.py',
                'dir': self.backend_dir,
                'description': '用户认证服务 (端口5003)'
            },
            {
                'name': 'text_service',
                'command': 'python text_extraction_service.py',
                'dir': self.backend_dir,
                'description': '文字提取服务 (端口5000)'
            },
            {
                'name': 'correction_service', 
                'command': 'python homework_correction_service.py',
                'dir': self.backend_dir,
                'description': '作业批改服务 (端口5001)'
            },
            {
                'name': 'question_service',
                'command': 'python similar_question_generator.py', 
                'dir': self.backend_dir,
                'description': '同类题生成服务 (端口5002)'
            },
            {
                'name': 'photo_search_service',
                'command': 'python photo_question_search_service.py', 
                'dir': self.backend_dir,
                'description': '拍照搜题服务 (端口5009)'
            },
            {
                'name': 'mistake_notes_service',
                'command': 'python mistake_notes_manager.py', 
                'dir': self.backend_dir,
                'description': '错题本服务 (端口5010)'
            },
            {
                'name': 'frontend_service',
                'command': 'python -c "import http.server, socketserver; PORT=8080; Handler=http.server.SimpleHTTPRequestHandler; with socketserver.TCPServer((\"0.0.0.0\", PORT), Handler) as httpd: print(\"前端静态服务器启动于 http://0.0.0.0:\", PORT); httpd.serve_forever()"',
                'dir': self.frontend_dir,
                'description': '前端静态服务器 (端口8080)'
            }
        ]
        
        # 启动所有服务
        for service in services:
            self.start_service(
                service['name'], 
                service['command'], 
                service['dir']
            )
            time.sleep(2)  # 等待服务启动
        
        print()
        print("========================================")
        print("🎉 所有服务已启动！")
        print("========================================")
        print("服务访问地址:")
        print("- 前端页面: http://[本机IP地址]:8080")
        print("- 用户认证服务: http://[本机IP地址]:5003")
        print("- 文字提取服务: http://[本机IP地址]:5000")
        print("- 作业批改服务: http://[本机IP地址]:5001") 
        print("- 同类题生成服务: http://[本机IP地址]:5002")
        print("- 拍照搜题服务: http://[本机IP地址]:5009")
        print("- 错题本服务: http://[本机IP地址]:5010")
        print()
        print("日志文件位置:")
        for name, log_file in self.log_files.items():
            print(f"- {name}: {log_file}")
        print()
        print("按 Ctrl+C 停止所有服务")
        print("========================================")
        
        try:
            # 监控服务状态
            while True:
                time.sleep(10)
                for name, service_info in self.processes.items():
                    if service_info['process'].poll() is not None:
                        print(f"⚠️  {name} 已意外停止")
                        
        except KeyboardInterrupt:
            self.stop_all_services()
    
    def stop_all_services(self):
        """停止所有服务"""
        print("\n正在停止所有服务...")
        
        for name, service_info in self.processes.items():
            process = service_info['process']
            log_file = service_info['log_file']
            
            if process.poll() is None:  # 进程还在运行
                print(f"停止 {name} (PID: {process.pid})...")
                process.terminate()
                
                # 等待进程结束
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                
                print(f"✅ {name} 已停止")
            
            # 关闭日志文件
            log_file.close()
        
        print("👋 所有服务已停止")

def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'stop':
        # 停止服务功能（可以扩展）
        print("请使用 Ctrl+C 来停止运行中的服务管理器")
        return
    
    manager = ServiceManager()
    manager.start_all_services()

if __name__ == "__main__":
    main()