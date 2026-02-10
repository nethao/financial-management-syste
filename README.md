# 财务管理系统

一个基于 Flask + MySQL 的财务管理系统，用于管理回款记录、合作单位和经办人信息。

## 功能特性

- ✅ **用户认证系统** - JWT 令牌认证
- ✅ **角色权限控制** - 管理员、财务主管、经办人、查看者四种角色
- ✅ **回款记录管理** - 创建、查询、筛选回款记录
- ✅ **数据模型** - 用户、合作单位、经办人、回款记录
- ✅ **现代化 UI** - 毛玻璃风格 + 深色模式 OLED 主题
- ✅ **完整测试** - 117 个单元测试，77% 代码覆盖率

## 技术栈

- **后端**: Flask 2.3.0
- **数据库**: MySQL 5.7+
- **ORM**: SQLAlchemy 2.0.0
- **认证**: JWT (PyJWT 2.8.0)
- **测试**: pytest 7.4.0 + hypothesis 6.82.0
- **前端**: HTML + Tailwind CSS 3.3.0
- **字体**: IBM Plex Sans

## 快速开始

### 1. 环境要求

- Python 3.8+
- MySQL 5.7+

### 2. 安装依赖

```bash
# 克隆项目
git clone https://github.com/your-username/financial-management-system.git
cd financial-management-system

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置数据库

复制环境变量示例文件并编辑：

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

编辑 `.env` 文件，设置数据库连接信息：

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

这将创建数据库、表结构和初始管理员账户。

### 5. 启动应用

```bash
python run.py
```

应用将在 http://localhost:5000 启动。

### 6. 登录系统

- **URL**: http://localhost:5000
- **默认账户**: 
  - 用户名: `admin`
  - 密码: `admin123`

## 项目结构

```
financial-management-system/
├── app/                    # 应用主目录
│   ├── models/            # 数据模型
│   ├── services/          # 业务逻辑
│   ├── api/              # API 路由
│   └── utils/            # 工具函数
├── config/                # 配置文件
├── tests/                 # 测试文件
│   └── unit/             # 单元测试
├── templates/             # HTML 模板
├── static/               # 静态文件
├── migrations/           # 数据库迁移
├── run.py               # 应用入口
├── init_db.py           # 数据库初始化
└── requirements.txt     # 依赖列表
```

## API 端点

### 身份验证

- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出
- `GET /api/auth/me` - 获取当前用户信息

### 回款记录

- `GET /api/payment-records` - 获取记录列表（支持筛选）
- `GET /api/payment-records/:id` - 获取单个记录
- `POST /api/payment-records` - 创建记录

## 角色权限

| 角色 | 权限 |
|------|------|
| **管理员** | 所有权限（CRUD所有数据、管理用户） |
| **财务主管** | 查看所有记录、创建/编辑/删除记录 |
| **经办人** | 查看和编辑自己的记录 |
| **查看者** | 只读权限 |

## 运行测试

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
- ✅ 117 个测试全部通过
- ✅ 77% 代码覆盖率

## 开发路线图

### 短期计划
- [ ] 完善回款记录管理（更新、删除功能）
- [ ] 合作单位管理模块
- [ ] 经办人管理模块

### 中期计划
- [ ] 报表和统计功能
- [ ] 数据导入导出（CSV）
- [ ] 搜索功能

### 长期计划
- [ ] 用户管理界面
- [ ] 系统优化和性能提升
- [ ] Docker 部署支持

## 文档

- [安装指南](INSTALL.md) - 详细的安装说明
- [快速启动](QUICKSTART.md) - 快速上手指南
- [MVP 快速启动](MVP_QUICKSTART.md) - MVP 版本说明
- [项目结构](PROJECT_STRUCTURE.md) - 项目结构详解
- [系统验证](SYSTEM_VERIFICATION.md) - 系统验证清单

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

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。
