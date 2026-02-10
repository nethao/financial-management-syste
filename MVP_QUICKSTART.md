# 财务管理系统 MVP 快速启动指南

## 系统概述

这是一个基于 Flask + MySQL 的财务管理系统 MVP（最小可行产品），实现了核心的回款记录管理功能。

## 已实现功能

### 后端核心功能
- ✅ 用户认证系统（JWT）
- ✅ 基于角色的权限控制（管理员、财务主管、经办人、查看者）
- ✅ 数据模型（用户、合作单位、经办人、回款记录）
- ✅ 回款记录 CRUD API
- ✅ 109 个单元测试全部通过

### 前端页面
- ✅ 登录页面（毛玻璃风格）
- ✅ 仪表板页面（统计展示）

## 快速启动步骤

### 1. 环境准备

确保已安装：
- Python 3.8+
- MySQL 5.7+

### 2. 安装依赖

```bash
cd financial-management-system

# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. 配置数据库

编辑 `.env` 文件（或创建新文件）：

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=financial_management
SECRET_KEY=your-secret-key-here
```

### 4. 初始化数据库

```bash
python init_db.py
```

这将：
- 创建数据库
- 创建所有表
- 创建初始管理员账户（用户名: admin, 密码: admin123）

### 5. 启动应用

```bash
python run.py
```

应用将在 http://localhost:5000 启动

### 6. 登录系统

1. 访问 http://localhost:5000
2. 使用默认管理员账户登录：
   - 用户名：`admin`
   - 密码：`admin123`

## API 端点

### 身份验证
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出
- `GET /api/auth/me` - 获取当前用户信息

### 回款记录
- `GET /api/payment-records` - 获取记录列表（支持筛选）
- `GET /api/payment-records/:id` - 获取单个记录
- `POST /api/payment-records` - 创建记录
- `PUT /api/payment-records/:id` - 更新记录（待实现）
- `DELETE /api/payment-records/:id` - 删除记录（待实现）

## 测试

运行所有测试：

```bash
# 运行所有测试
pytest

# 运行测试并查看覆盖率
pytest --cov=app --cov-report=html

# 查看覆盖率报告
# Windows: start htmlcov/index.html
# Mac: open htmlcov/index.html
# Linux: xdg-open htmlcov/index.html
```

当前测试状态：
- ✅ 109 个测试全部通过
- ✅ 平均代码覆盖率 90%+

## 角色权限说明

| 角色 | 权限 |
|------|------|
| **管理员** | 所有权限（CRUD所有数据、管理用户） |
| **财务主管** | 查看所有记录、创建/编辑/删除记录 |
| **经办人** | 查看和编辑自己的记录 |
| **查看者** | 只读权限 |

## 下一步开发

MVP 已完成核心功能，后续可以继续实现：

1. **完善回款记录管理**
   - 更新和删除记录的 API
   - 高级筛选功能
   - 搜索功能

2. **合作单位和经办人管理**
   - CRUD API 和页面
   - 汇总统计功能

3. **报表和统计**
   - 按回款行统计
   - 按经办人统计
   - 趋势分析图表

4. **数据导入导出**
   - CSV 导入
   - CSV 导出

5. **前端完善**
   - 回款记录管理页面
   - 合作单位管理页面
   - 经办人管理页面
   - 报表页面

## 故障排除

### 数据库连接失败
- 检查 MySQL 服务是否运行
- 检查 `.env` 文件中的数据库配置
- 确认数据库用户有创建数据库的权限

### 导入错误
- 确保虚拟环境已激活
- 确保所有依赖已安装：`pip install -r requirements.txt`

### 测试失败
- 确保测试数据库配置正确
- 运行 `pytest -v` 查看详细错误信息

## 技术栈

- **后端**: Flask 2.3.0
- **数据库**: MySQL 5.7+
- **ORM**: SQLAlchemy 2.0.0
- **认证**: JWT (PyJWT)
- **测试**: pytest + hypothesis
- **前端**: HTML + Tailwind CSS + Vanilla JavaScript

## 联系支持

如有问题，请查看：
- `INSTALL.md` - 详细安装说明
- `PROJECT_STRUCTURE.md` - 项目结构说明
- 测试文件 - 了解各模块的使用方式
