#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能作业批改系统 - 服务器部署启动脚本
用于在生产环境中启动所有后端服务
"""

import subprocess
import time
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("deployment.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("DeploymentManager")

class DeploymentManager:
    def __init__(self):
        # 获取项目根目录
        self.project_root = Path(__file__).parent.parent
        self.backend_dir = self.project_root / "backend"
        
        # 设置服务配置
        self.server_host = os.getenv("SERVER_HOST", "0.0.0.0")
        
        # 定义服务配置
        self.services = [
            {
                'name': 'auth_service',
                'file': 'user_auth_service.py',
                'port': 5003,
                'description': '用户认证服务'
            },
            {
                'name': 'text_service',
                'file': 'text_extraction_service.py',
                'port': 5000,
                'description': '文字提取服务'
            },
            {
                'name': 'correction_service', 
                'file': 'homework_correction_service.py',
                'port': 5001,
                'description': '作业批改服务'
            },
            {
                'name': 'question_service',
                'file': 'similar_question_generator.py', 
                'port': 5002,
                'description': '同类题生成服务'
            },
            {
                'name': 'photo_search_service',
                'file': 'photo_question_search_service.py', 
                'port': 5009,
                'description': '拍照搜题服务'
            },
            {
                'name': 'mistake_notes_service',
                'file': 'mistake_notes_manager.py', 
                'port': 5010,
                'description': '错题本服务'
            }
        ]
        
        self.processes = {}
    
    def start_service(self, service_config):
        """启动单个服务"""
        name = service_config['name']
        file = service_config['file']
        port = service_config['port']
        description = service_config['description']
        
        logger.info(f"启动 {description} (端口{port})...")
        
        # 构建命令 - 使用 nohup 确保服务在后台持续运行
        command = f"nohup python3 {file} > {name}.log 2>&1 &"
        
        try:
            # 执行命令
            subprocess.run(
                command,
                cwd=self.backend_dir,
                shell=True,
                check=True
            )
            
            # 等待服务启动
            time.sleep(3)
            
            # 检查服务是否成功启动（查找监听指定端口的进程）
            check_command = f"lsof -i:{port} | grep LISTEN"
            result = subprocess.run(
                check_command,
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                # 提取进程ID
                pid = result.stdout.strip().split()[1]
                logger.info(f"✅ {description} 已启动 (端口{port}, PID: {pid})")
                self.processes[name] = {
                    'port': port,
                    'pid': pid
                }
                return True
            else:
                logger.error(f"❌ {description} 启动失败，请检查 {self.backend_dir / f'{name}.log'} 查看详细错误信息")
                return False
                
        except Exception as e:
            logger.error(f"❌ 启动 {description} 时出错: {str(e)}")
            return False
    
    def start_all_services(self):
        """启动所有后端服务"""
        logger.info("=" * 50)
        logger.info("智能作业批改系统 - 后端服务部署")
        logger.info("=" * 50)
        
        # 确保工作目录存在
        if not self.backend_dir.exists():
            logger.error(f"❌ 后端目录不存在: {self.backend_dir}")
            sys.exit(1)
        
        # 检查Python环境
        try:
            result = subprocess.run(
                ["python3", "-c", "print('Python环境正常')"],
                capture_output=True,
                text=True
            )
            logger.info(f"✅ Python环境: {result.stdout.strip()}")
        except Exception as e:
            logger.error(f"❌ Python环境检查失败: {str(e)}")
            sys.exit(1)
        
        # 检查必要的Python包
        required_packages = ["flask", "flask_cors", "requests", "python-dotenv"]
        for package in required_packages:
            try:
                subprocess.run(
                    ["python3", "-c", f"import {package.replace('-', '_')}"],
                    check=True,
                    capture_output=True
                )
                logger.info(f"✅ 已安装包: {package}")
            except subprocess.CalledProcessError:
                logger.warning(f"⚠️  未安装包: {package}，请使用 pip install {package} 安装")
        
        # 启动所有服务
        success_count = 0
        for service in self.services:
            if self.start_service(service):
                success_count += 1
        
        # 显示启动结果摘要
        logger.info("\n" + "=" * 50)
        if success_count == len(self.services):
            logger.info(f"🎉 所有服务已成功启动 ({success_count}/{len(self.services)})")
        else:
            logger.warning(f"⚠️  部分服务启动失败 ({success_count}/{len(self.services)})")
        logger.info("=" * 50)
        
        # 显示服务访问信息
        logger.info("\n服务访问地址:")
        for name, info in self.processes.items():
            service_config = next(s for s in self.services if s['name'] == name)
            logger.info(f"- {service_config['description']}: http://{self.server_host}:{info['port']}")
        
        logger.info("\n管理命令:")
        logger.info("- 查看服务日志: tail -f backend/{服务名称}.log")
        logger.info("- 停止特定服务: kill {PID}")
        logger.info("- 重启服务: 先停止再使用本脚本重新启动")
    
    def stop_all_services(self):
        """停止所有服务"""
        logger.info("\n正在停止所有服务...")
        
        for name, info in self.processes.items():
            service_config = next(s for s in self.services if s['name'] == name)
            logger.info(f"停止 {service_config['description']} (PID: {info['pid']})...")
            
            try:
                subprocess.run(
                    ["kill", info['pid']],
                    check=True
                )
                logger.info(f"✅ {service_config['description']} 已停止")
            except Exception as e:
                logger.error(f"❌ 停止 {service_config['description']} 时出错: {str(e)}")
        
        self.processes.clear()
        logger.info("\n👋 所有服务管理已完成")

def main():
    manager = DeploymentManager()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'stop':
        manager.stop_all_services()
    else:
        manager.start_all_services()

if __name__ == "__main__":
    main()
