# 项目结构说明

本文档说明财务管理系统的项目结构和各文件的用途。

## 目录结构

```
financial-management-system/
├── app/                          # 应用程序主目录
│   ├── __init__.py              # 应用初始化，创建 Flask 实例
│   ├── models/                  # 数据模型（ORM）
│   │   └── __init__.py
│   ├── services/                # 业务逻辑服务
│   │   └── __init__.py
│   ├── api/                     # REST API 端点
│   │   └── __init__.py
│   └── utils/                   # 工具函数
│       └── __init__.py
│
├── config/                       # 配置文件
│   ├── __init__.py
│   └── config.py                # 应用配置类
│
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── conftest.py              # pytest 配置和夹具
│   ├── unit/                    # 单元测试
│   │   ├── __init__.py
│   │   ├── test_app.py          # 应用测试
│   │   └── test_config.py       # 配置测试
│   ├── integration/             # 集成测试
│   │   └── __init__.py
│   └── property/                # 基于属性的测试
│       └── __init__.py
│
├── static/                       # 静态文件（CSS、JS、图片）
│   └── .gitkeep
│
├── templates/                    # HTML 模板
│   └── .gitkeep
│
├── migrations/                   # 数据库迁移文件
│   └── .gitkeep
│
├── .env.example                  # 环境变量示例文件
├── .gitignore                    # Git 忽略文件
├── init_db.py                    # 数据库初始化脚本
├── test_db_connection.py         # 数据库连接测试脚本
├── run.py                        # 应用入口文件
├── requirements.txt              # Python 依赖包列表
├── pytest.ini                    # pytest 配置文件
├── Makefile                      # Make 命令文件
├── setup.sh                      # Linux/Mac 设置脚本
├── setup.ps1                     # Windows PowerShell 设置脚本
├── README.md                     # 项目说明文档
├── INSTALL.md                    # 详细安装指南
├── QUICKSTART.md                 # 快速开始指南
└── PROJECT_STRUCTURE.md          # 本文件
```

## 核心文件说明

### 应用程序文件

#### `app/__init__.py`
- **用途**: 应用工厂函数，创建和配置 Flask 应用实例
- **功能**:
  - 初始化 Flask 应用
  - 配置数据库连接
  - 注册蓝图（API 路由）
  - 设置 CORS
  - 注册错误处理器

#### `config/config.py`
- **用途**: 应用配置管理
- **功能**:
  - 定义不同环境的配置（开发、测试、生产）
  - 数据库连接配置
  - JWT 认证配置
  - 应用密钥配置

#### `run.py`
- **用途**: 应用启动入口
- **功能**: 创建应用实例并启动开发服务器

### 数据库文件

#### `init_db.py`
- **用途**: 数据库初始化脚本
- **功能**:
  - 创建数据库（如果不存在）
  - 创建所有数据库表
  - 创建初始数据（管理员用户等）

#### `test_db_connection.py`
- **用途**: 数据库连接测试工具
- **功能**:
  - 验证数据库连接配置
  - 检查数据库是否存在
  - 诊断连接问题

### 测试文件

#### `tests/conftest.py`
- **用途**: pytest 配置文件
- **功能**:
  - 定义测试夹具（fixtures）
  - 配置测试数据库
  - 提供测试客户端

#### `tests/unit/test_config.py`
- **用途**: 配置测试
- **功能**: 验证不同环境的配置是否正确加载

#### `tests/unit/test_app.py`
- **用途**: 应用测试
- **功能**: 验证应用实例是否正确创建

#### `pytest.ini`
- **用途**: pytest 配置文件
- **功能**:
  - 配置测试路径
  - 配置测试标记
  - 配置代码覆盖率报告

### 配置文件

#### `.env.example`
- **用途**: 环境变量示例文件
- **功能**: 提供环境变量配置模板
- **使用**: 复制为 `.env` 并填入实际值

#### `requirements.txt`
- **用途**: Python 依赖包列表
- **功能**: 定义项目所需的所有 Python 包及版本

#### `.gitignore`
- **用途**: Git 忽略文件
- **功能**: 指定不应提交到版本控制的文件和目录

### 设置脚本

#### `setup.sh` (Linux/Mac)
- **用途**: 自动化项目设置脚本
- **功能**:
  - 创建虚拟环境
  - 安装依赖包
  - 创建 .env 文件

#### `setup.ps1` (Windows)
- **用途**: Windows PowerShell 设置脚本
- **功能**: 与 setup.sh 相同，适用于 Windows

#### `Makefile`
- **用途**: Make 命令定义
- **功能**: 提供便捷的命令别名
- **常用命令**:
  - `make install` - 安装依赖
  - `make test` - 运行测试
  - `make run` - 启动应用
  - `make init-db` - 初始化数据库

### 文档文件

#### `README.md`
- **用途**: 项目概述文档
- **内容**:
  - 项目简介
  - 技术栈
  - 项目结构
  - 快速开始指南

#### `INSTALL.md`
- **用途**: 详细安装指南
- **内容**:
  - 系统要求
  - 详细安装步骤
  - 常见问题解决方案

#### `QUICKSTART.md`
- **用途**: 快速开始指南
- **内容**:
  - 5 分钟快速设置
  - 基本使用说明
  - 常见问题

## 模块说明

### app/models/
**用途**: 数据模型定义

将包含的模型：
- `User` - 用户模型
- `PaymentRecord` - 回款记录模型
- `CooperationUnit` - 合作单位模型
- `Operator` - 经办人模型

### app/services/
**用途**: 业务逻辑服务

将包含的服务：
- `AuthService` - 身份验证服务
- `PaymentRecordService` - 回款记录服务
- `CooperationUnitService` - 合作单位服务
- `OperatorService` - 经办人服务
- `ReportService` - 报表服务
- `ImportExportService` - 导入导出服务
- `SearchService` - 搜索服务

### app/api/
**用途**: REST API 端点

将包含的蓝图：
- `auth_bp` - 身份验证端点
- `payment_records_bp` - 回款记录端点
- `cooperation_units_bp` - 合作单位端点
- `operators_bp` - 经办人端点
- `reports_bp` - 报表端点
- `import_export_bp` - 导入导出端点
- `search_bp` - 搜索端点

### app/utils/
**用途**: 工具函数

将包含的工具：
- 日期处理函数
- 数据验证函数
- 错误处理函数
- 装饰器（权限检查等）

## 开发流程

### 1. 添加新功能

1. 在 `app/models/` 中定义数据模型
2. 在 `app/services/` 中实现业务逻辑
3. 在 `app/api/` 中创建 API 端点
4. 在 `tests/` 中编写测试

### 2. 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/unit/test_config.py

# 查看覆盖率
pytest --cov=app --cov-report=html
```

### 3. 数据库迁移

```bash
# 创建迁移
flask db migrate -m "描述"

# 应用迁移
flask db upgrade
```

### 4. 代码质量

```bash
# 格式化代码
black app/ tests/

# 检查代码风格
flake8 app/ tests/
```

## 配置管理

### 环境变量

所有敏感配置都通过环境变量管理：

- `SECRET_KEY` - Flask 密钥
- `JWT_SECRET_KEY` - JWT 密钥
- `DB_HOST` - 数据库主机
- `DB_PORT` - 数据库端口
- `DB_NAME` - 数据库名称
- `DB_USER` - 数据库用户
- `DB_PASSWORD` - 数据库密码

### 配置类

- `DevelopmentConfig` - 开发环境配置
- `TestingConfig` - 测试环境配置
- `ProductionConfig` - 生产环境配置

## 测试策略

### 单元测试 (tests/unit/)
- 测试单个函数和方法
- 使用模拟（mocks）隔离依赖
- 快速执行

### 集成测试 (tests/integration/)
- 测试组件之间的交互
- 使用测试数据库
- 验证 API 端点

### 属性测试 (tests/property/)
- 使用 Hypothesis 进行基于属性的测试
- 验证通用正确性属性
- 发现边缘情况

## 下一步

1. 实现数据模型（任务 2）
2. 实现身份验证模块（任务 4）
3. 实现业务逻辑服务（任务 5-10）
4. 实现 API 端点（任务 12）
5. 实现前端页面（任务 13）

## 参考资料

- Flask 文档: https://flask.palletsprojects.com/
- SQLAlchemy 文档: https://docs.sqlalchemy.org/
- pytest 文档: https://docs.pytest.org/
- Hypothesis 文档: https://hypothesis.readthedocs.io/
