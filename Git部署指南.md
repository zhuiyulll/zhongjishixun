# Git仓库部署步骤指南

## 前提条件

请确保您的系统已安装Git。如果尚未安装，可以通过以下方式安装：

### Windows系统安装Git
1. 访问 [Git官网](https://git-scm.com/download/win) 下载Windows版本Git
2. 双击安装程序，按照默认选项完成安装
3. 安装完成后，打开命令提示符(cmd)或PowerShell，输入`git --version`验证安装成功

## 部署步骤

### 1. 初始化Git仓库

打开命令提示符(cmd)或PowerShell，导航到项目目录：

```bash
cd "C:\Users\16685\Documents\xwechat_files\wxid_b6mptc96cq2i22_9481\msg\file\2025-12\实训重写 (3) - 副本\实训重写 (3) - 副本\实训重写"

# 初始化Git仓库
git init
```

### 2. 配置Git用户信息

```bash
# 设置用户名
git config user.name "Your Name"

# 设置邮箱
git config user.email "your.email@example.com"
```

### 3. 创建.gitignore文件（可选但推荐）

在项目根目录创建`.gitignore`文件，添加以下内容以避免提交不必要的文件：

```
# Python相关
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# 数据库文件
*.db

# 日志文件
*.log
logs/

# 环境变量
.env
.env.local
.env.development.local
.env.test.local
.env.production.local

# IDE相关
.idea/
.vscode/
*.swp
*.swo

# 操作系统相关
.DS_Store
Thumbs.db

# 临时文件
*.tmp
*.temp
.cache/
```

### 4. 添加文件到暂存区

```bash
# 添加所有文件
git add .

# 或者只添加特定文件
git add README.md .gitignore
```

### 5. 提交到本地仓库

```bash
git commit -m "首次提交智能作业批改系统"
```

### 6. 关联远程仓库

```bash
git remote add origin https://github.com/zhuiyulll/zhongjishixun.git
```

### 7. 推送到远程main分支

```bash
# 首次推送，设置上游分支
git push -u origin main

# 后续推送可以直接使用
git push
```

## 常见问题处理

### 推送失败的可能原因：

1. **权限问题**：确保您有权限推送到GitHub仓库
2. **网络问题**：检查网络连接是否正常
3. **远程仓库不存在**：确认GitHub上已创建同名仓库
4. **认证问题**：可能需要输入GitHub账号密码或使用SSH密钥

### 解决方案：

如果使用HTTPS连接遇到认证问题，可以考虑配置Git凭证缓存：

```bash
# 缓存凭证15分钟
git config --global credential.helper cache

# 缓存凭证更长时间（24小时）
git config --global credential.helper "cache --timeout=86400"
```

## 完成部署

部署成功后，您可以在GitHub仓库页面查看项目文件。其他团队成员也可以通过克隆仓库获取项目代码：

```bash
git clone https://github.com/zhuiyulll/zhongjishixun.git
```

祝您部署顺利！
