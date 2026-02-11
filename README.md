# 财务管理系统

一个基于 Flask 的财务管理系统，用于管理回款记录、合作单位和经办人信息。

## 功能特性

- ✅ 用户认证和授权（JWT）
- ✅ 基于角色的权限控制（管理员、主管、操作员、查看者）
- ✅ 用户管理（CRUD）
- ✅ 经办人管理（CRUD，含编辑功能）
- ✅ 合作单位管理（CRUD，含编辑功能）
- ✅ 回款记录管理
- ✅ 数据统计和仪表板
- ✅ 响应式管理后台界面

## 技术栈

### 后端
- Python 3.10+
- Flask 3.0.0
- SQLAlchemy 2.0
- MySQL 8.0
- JWT 认证

### 前端
- HTML5
- Tailwind CSS 3.x
- JavaScript (原生)
- IBM Plex Sans 字体

### 部署
- Nginx
- Gunicorn
- Supervisor
- Ubuntu 24.04

## 快速开始

### 环境要求

- Python 3.10 或更高版本
- MySQL 8.0 或更高版本
- pip 和 venv

### 安装步骤

1. 克隆仓库
```bash
git clone <repository-url>
cd financial-management-system
```

2. 创建虚拟环境
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等信息
```

5. 创建数据库
```sql
CREATE DATABASE financial_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

6. 初始化数据库
```bash
python init_db.py
python create_admin.py
```

7. 启动应用
```bash
python run.py
```

访问 http://127.0.0.1:5000

## 默认账号

- 用户名: `admin`
- 密码: `Admin123!@#`

## 项目结构

```
financial-management-system/
├── app/
│   ├── api/              # API 路由
│   ├── models/           # 数据模型
│   ├── services/         # 业务逻辑
│   └── utils/            # 工具函数
├── config/               # 配置文件
├── migrations/           # 数据库迁移
├── templates/            # HTML 模板
├── tests/                # 测试文件
├── requirements.txt      # Python 依赖
├── run.py               # 应用入口
└── init_db.py           # 数据库初始化
```

## 角色权限

| 功能 | 管理员 | 主管 | 操作员 | 查看者 |
|------|--------|------|--------|--------|
| 用户管理 | ✅ | ❌ | ❌ | ❌ |
| 经办人管理 | ✅ | ✅ | ❌ | ❌ |
| 合作单位管理 | ✅ | ✅ | ❌ | ❌ |
| 创建回款记录 | ✅ | ✅ | ✅ | ❌ |
| 编辑自己的记录 | ✅ | ✅ | ✅ | ❌ |
| 编辑他人的记录 | ✅ | ✅ | ❌ | ❌ |
| 删除记录 | ✅ | ✅ | ❌ | ❌ |
| 查看数据 | ✅ | ✅ | ✅ | ✅ |

## 部署

详细部署说明请参考 [DEPLOYMENT_SUMMARY.md](DEPLOYMENT_SUMMARY.md)

### 生产环境部署

```bash
# 使用部署脚本
chmod +x deploy.sh
./deploy.sh
```

## 测试

```bash
# 运行所有测试
pytest

# 查看测试覆盖率
pytest --cov=app tests/
```

## API 文档

### 认证
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出

### 用户管理
- `GET /api/users` - 获取用户列表
- `POST /api/users` - 创建用户
- `PUT /api/users/<id>` - 更新用户
- `DELETE /api/users/<id>` - 删除用户

### 经办人管理
- `GET /api/operators` - 获取经办人列表
- `POST /api/operators` - 创建经办人
- `PUT /api/operators/<id>` - 更新经办人
- `DELETE /api/operators/<id>` - 删除经办人

### 合作单位管理
- `GET /api/cooperation-units` - 获取合作单位列表
- `POST /api/cooperation-units` - 创建合作单位
- `PUT /api/cooperation-units/<id>` - 更新合作单位
- `DELETE /api/cooperation-units/<id>` - 删除合作单位

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 更新日志

### v1.2.0 (2026-02-10)
- ✨ 新增合作单位编辑功能
- ✨ 新增经办人编辑功能
- ✨ 新增用户密码修改功能
- 🎨 优化管理后台界面
- 🐛 修复权限控制问题

### v1.1.0 (2026-02-08)
- ✨ 新增管理后台页面
- ✨ 新增回款记录管理页面
- ✨ 实现完整的 CRUD 功能

### v1.0.0 (2026-02-05)
- 🎉 初始版本发布
- ✨ 基础功能实现
- ✨ 用户认证和授权
- ✨ 数据模型和 API

## 联系方式

如有问题，请提交 Issue 或联系开发团队。
