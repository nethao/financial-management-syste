# 安装指南

本文档提供财务管理系统的详细安装步骤。

## 系统要求

- Python 3.8 或更高版本
- MySQL 8.0 或更高版本
- pip（Python 包管理器）
- 虚拟环境工具（venv）

## 安装步骤

### 1. 克隆或下载项目

```bash
# 如果使用 Git
git clone <repository-url>
cd financial-management-system

# 或者直接进入项目目录
cd financial-management-system
```

### 2. 自动设置（推荐）

#### Linux/Mac

```bash
chmod +x setup.sh
./setup.sh
```

#### Windows PowerShell

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\setup.ps1
```

### 3. 手动设置

如果自动设置脚本无法运行，请按照以下步骤手动设置：

#### 3.1 创建虚拟环境

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

#### 3.2 升级 pip

```bash
pip install --upgrade pip
```

#### 3.3 安装依赖包

```bash
pip install -r requirements.txt
```

#### 3.4 配置环境变量

```bash
# 复制示例配置文件
cp .env.example .env

# 编辑 .env 文件，设置数据库连接信息
# Linux/Mac
nano .env

# Windows
notepad .env
```

编辑以下配置项：

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=financial_management
DB_USER=root
DB_PASSWORD=your-password-here
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
```

### 4. 安装和配置 MySQL

#### 4.1 安装 MySQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql
sudo systemctl enable mysql
```

**macOS (使用 Homebrew):**
```bash
brew install mysql
brew services start mysql
```

**Windows:**
从 [MySQL 官网](https://dev.mysql.com/downloads/mysql/) 下载并安装 MySQL。

#### 4.2 配置 MySQL

```bash
# 运行安全配置脚本
sudo mysql_secure_installation

# 登录 MySQL
mysql -u root -p

# 创建数据库用户（可选）
CREATE USER 'financial_user'@'localhost' IDENTIFIED BY 'your-password';
GRANT ALL PRIVILEGES ON financial_management.* TO 'financial_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 5. 测试数据库连接

```bash
python test_db_connection.py
```

如果连接成功，您将看到：

```
✓ 成功连接到 MySQL 服务器
✓ 数据库连接测试通过！
```

### 6. 初始化数据库

```bash
python init_db.py
```

这将：
- 创建数据库（如果不存在）
- 创建所有数据库表
- 创建初始管理员用户

### 7. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定类型的测试
pytest tests/unit/
pytest tests/integration/
pytest tests/property/

# 查看测试覆盖率
pytest --cov=app --cov-report=html
```

### 8. 启动应用

```bash
python run.py
```

应用将在 http://localhost:5000 启动。

## 验证安装

### 检查应用是否运行

打开浏览器访问：http://localhost:5000

### 检查 API 端点

```bash
# 测试健康检查端点（如果已实现）
curl http://localhost:5000/api/health
```

## 常见问题

### 问题 1: 无法连接到 MySQL

**解决方案:**
1. 确认 MySQL 服务正在运行
2. 检查 .env 文件中的数据库配置
3. 确认数据库用户有足够的权限

### 问题 2: 导入错误

**解决方案:**
1. 确认虚拟环境已激活
2. 重新安装依赖：`pip install -r requirements.txt`
3. 检查 Python 版本：`python --version`

### 问题 3: 端口已被占用

**解决方案:**
修改 `run.py` 中的端口号：

```python
app.run(host='0.0.0.0', port=5001, debug=True)
```

### 问题 4: 权限错误（Linux/Mac）

**解决方案:**
```bash
chmod +x setup.sh
chmod +x init_db.py
```

## 开发环境设置

### 代码格式化

```bash
# 格式化代码
black app/ tests/

# 检查代码风格
flake8 app/ tests/
```

### 数据库迁移

```bash
# 创建迁移
flask db migrate -m "描述"

# 应用迁移
flask db upgrade

# 回滚迁移
flask db downgrade
```

## 生产环境部署

生产环境部署请参考 `DEPLOYMENT.md` 文档（待创建）。

## 获取帮助

如果遇到问题，请：
1. 查看日志文件
2. 检查配置文件
3. 运行测试以诊断问题
4. 查阅项目文档

## 下一步

安装完成后，请参考：
- `README.md` - 项目概述和使用说明
- `docs/` - 详细文档（待创建）
- `tests/` - 测试示例
