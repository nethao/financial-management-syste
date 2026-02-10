# 快速开始指南

本指南帮助您快速设置和运行财务管理系统。

## 前提条件

在开始之前，请确保已安装：

- ✅ Python 3.8+ （检查：`python --version` 或 `python3 --version`）
- ✅ MySQL 8.0+ （检查：`mysql --version`）
- ✅ pip （检查：`pip --version`）

## 5 分钟快速设置

### 步骤 1: 设置虚拟环境和安装依赖

**Linux/Mac:**
```bash
# 运行自动设置脚本
chmod +x setup.sh
./setup.sh
```

**Windows PowerShell:**
```powershell
# 运行自动设置脚本
.\setup.ps1
```

**或者手动设置:**
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2: 配置数据库

1. 确保 MySQL 服务正在运行
2. 复制并编辑配置文件：

```bash
cp .env.example .env
```

3. 编辑 `.env` 文件，设置数据库连接信息：

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=financial_management
DB_USER=root
DB_PASSWORD=你的MySQL密码
SECRET_KEY=随机生成的密钥
JWT_SECRET_KEY=随机生成的JWT密钥
```

### 步骤 3: 测试数据库连接

```bash
python test_db_connection.py
```

如果看到 "✓ 数据库连接测试通过！"，继续下一步。

### 步骤 4: 初始化数据库

```bash
python init_db.py
```

这将创建数据库和所有必需的表。

### 步骤 5: 运行测试（可选）

```bash
pytest
```

### 步骤 6: 启动应用

```bash
python run.py
```

应用将在 http://localhost:5000 启动。

## 使用 Makefile（Linux/Mac）

如果您的系统支持 `make`，可以使用以下命令：

```bash
make install      # 安装依赖
make test-db      # 测试数据库连接
make init-db      # 初始化数据库
make test         # 运行测试
make run          # 启动应用
```

## 验证安装

### 1. 检查应用是否运行

打开浏览器访问：http://localhost:5000

### 2. 运行测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/

# 查看测试覆盖率
pytest --cov=app --cov-report=html
```

## 下一步

- 📖 阅读 `README.md` 了解项目概述
- 📚 查看 `INSTALL.md` 获取详细安装说明
- 🔧 查看 `.kiro/specs/financial-management-system/` 了解需求和设计
- 🧪 查看 `tests/` 目录了解测试示例

## 常见问题

### Q: 虚拟环境激活失败？
**A:** 确保您在项目根目录，并使用正确的激活命令。

### Q: 无法连接到 MySQL？
**A:** 
1. 检查 MySQL 服务是否运行
2. 验证 `.env` 文件中的数据库配置
3. 确认数据库用户有足够的权限

### Q: 导入错误？
**A:** 
1. 确认虚拟环境已激活（命令行前应显示 `(venv)`）
2. 重新安装依赖：`pip install -r requirements.txt`

### Q: 端口 5000 已被占用？
**A:** 编辑 `run.py`，将端口改为其他值（如 5001）。

## 获取帮助

如果遇到问题：
1. 查看错误日志
2. 检查 `.env` 配置
3. 运行 `python test_db_connection.py` 诊断数据库连接
4. 查阅 `INSTALL.md` 获取详细说明

## 开发工作流

```bash
# 1. 激活虚拟环境
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. 进行代码更改

# 3. 运行测试
pytest

# 4. 格式化代码
black app/ tests/

# 5. 检查代码风格
flake8 app/ tests/

# 6. 提交更改
git add .
git commit -m "描述"
```

祝您使用愉快！🎉
