# 智能作业批改系统 - 后端部署教程

## 📋 目录

- [1. 部署前准备](#1-部署前准备)
- [2. 服务器环境配置](#2-服务器环境配置)
- [3. 项目部署步骤](#3-项目部署步骤)
- [4. 环境变量配置](#4-环境变量配置)
- [5. 启动后端服务](#5-启动后端服务)
- [6. 服务管理](#6-服务管理)
- [7. 前端配置](#7-前端配置)
- [8. 常见问题排查](#8-常见问题排查)

## 1. 部署前准备

### 1.1 硬件需求

- CPU: 1核或以上
- 内存: 2GB或以上
- 存储: 10GB或以上可用空间

### 1.2 软件需求

- **操作系统**: Linux (推荐Ubuntu 20.04 LTS)
- **Python**: 3.8 或更高版本
- **网络**: 开放相关端口 (5000-5010, 8080)

### 1.3 必要账户

- 具有sudo权限的服务器账户

## 2. 服务器环境配置

### 2.1 连接服务器

使用SSH连接到您的服务器：

```bash
ssh username@服务器IP地址
```

### 2.2 更新系统软件

```bash
sudo apt update
sudo apt upgrade -y
```

### 2.3 安装Python环境

```bash
# 安装Python3和pip
sudo apt install python3 python3-pip python3-venv -y

# 验证安装
python3 --version
pip3 --version
```

### 2.4 安装必要的系统工具

```bash
sudo apt install git curl wget -y
```

### 2.5 配置防火墙

```bash
# 查看防火墙状态
sudo ufw status

# 允许SSH连接
sudo ufw allow ssh

# 允许服务端口
sudo ufw allow 5000:5010/tcp
sudo ufw allow 8080/tcp

# 启用防火墙
sudo ufw enable
```

## 3. 项目部署步骤

### 3.1 创建项目目录

```bash
mkdir -p ~/projects
cd ~/projects
```

### 3.2 克隆项目代码

如果您的项目代码托管在Git仓库中：

```bash
git clone https://your-repository-url.git
cd 项目目录名称
```

或者，您可以通过其他方式将项目文件上传到服务器。

### 3.3 创建Python虚拟环境

```bash
# 在项目根目录下创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

### 3.4 安装项目依赖

```bash
# 安装后端依赖
pip install -r backend/requirements.txt

# 安装部署工具依赖
pip install -r deployment/requirements.txt
```

## 4. 环境变量配置

### 4.1 创建环境变量文件

在`backend`目录下创建`.env`文件：

```bash
cd backend
cp .env.example .env
```

### 4.2 编辑环境变量

使用文本编辑器（如nano或vim）编辑`.env`文件：

```bash
nano .env
```

按照模板配置以下环境变量：

```dotenv
# 服务器配置
SERVER_HOST=0.0.0.0

# 豆包API配置（请替换为您的实际API密钥）
ARK_API_KEY=your_ark_api_key_here
BASE_URL=https://api.doubao.com/ai
```

**注意：** `ARK_API_KEY`必须替换为有效的API密钥才能正常使用文字识别功能。

## 5. 启动后端服务

### 5.1 使用部署脚本启动服务

```bash
# 返回项目根目录
cd ..

# 赋予脚本执行权限
chmod +x deploy_server.py

# 启动所有后端服务
python3 deploy_server.py
```

脚本会自动启动所有后端服务，并在控制台显示启动状态和访问地址。

### 5.2 验证服务启动

等待服务启动完成后，可以通过以下命令检查服务是否正常运行：

```bash
# 检查服务进程
ps aux | grep python

# 检查端口监听状态
netstat -tulpn | grep python
```

## 6. 服务管理

### 6.1 查看服务日志

```bash
# 查看特定服务的日志
tail -f backend/服务名称.log

# 例如，查看用户认证服务日志
tail -f backend/auth_service.log
```

### 6.2 停止服务

```bash
# 使用部署脚本停止所有服务
python3 deploy_server.py stop

# 或者手动停止特定服务
kill 进程ID
```

### 6.3 重启服务

```bash
# 先停止服务
python3 deploy_server.py stop

# 再重新启动
python3 deploy_server.py
```

### 6.4 设置服务开机自启

创建systemd服务配置文件，使服务能够开机自动启动：

```bash
sudo nano /etc/systemd/system/homework-system.service
```

添加以下内容（请根据实际路径修改）：

```ini
[Unit]
Description=智能作业批改系统后端服务
After=network.target

[Service]
User=您的用户名
WorkingDirectory=~/projects/项目目录名称
ExecStart=/usr/bin/python3 deploy_server.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

启用并启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable homework-system.service
sudo systemctl start homework-system.service
```

## 7. 前端配置

### 7.1 启动前端服务

```bash
# 启动前端静态文件服务
cd frontend
python -m http.server 8080
```

### 7.2 配置前端API地址

根据服务器实际IP地址，更新前端代码中的API调用地址。

## 8. 常见问题排查

### 8.1 服务无法启动

- 检查端口是否被占用
- 查看服务日志获取详细错误信息
- 确认环境变量配置正确

### 8.2 API调用失败

- 检查ARK_API_KEY是否有效
- 确认网络连接正常
- 查看服务日志中的错误信息

### 8.3 端口访问问题

- 检查防火墙规则是否正确配置
- 确认服务器安全组设置允许相关端口访问

### 8.4 服务异常中断

- 检查服务器内存和CPU使用情况
- 查看系统日志和应用日志
- 考虑增加服务器资源或优化代码

## 🚀 部署完成

现在您的智能作业批改系统已经成功部署在服务器上，可以通过以下地址访问：

- 前端界面：http://服务器IP地址:8080
- 后端API：http://服务器IP地址:端口号/API路径

祝您使用愉快！
