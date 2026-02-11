#!/bin/bash
# 财务管理系统部署脚本
# 适用于 Ubuntu 24.04

set -e  # 遇到错误立即退出

echo "=========================================="
echo "财务管理系统 - 自动部署脚本"
echo "=========================================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# 配置变量
APP_NAME="financial-management-system"
APP_DIR="/opt/$APP_NAME"
MYSQL_ROOT_PASSWORD="FinanceDB@2026"
DB_NAME="financial_management"
DB_USER="finance_user"
DB_PASSWORD="Finance@Pass2026"
APP_PORT=5000

echo -e "${YELLOW}步骤 1/10: 更新系统包${NC}"
apt-get update -qq
apt-get upgrade -y -qq

echo -e "${GREEN}✓ 系统包更新完成${NC}"
echo ""

echo -e "${YELLOW}步骤 2/10: 安装基础依赖${NC}"
apt-get install -y -qq \
    python3 \
    python3-pip \
    python3-venv \
    git \
    nginx \
    supervisor \
    ufw

echo -e "${GREEN}✓ 基础依赖安装完成${NC}"
echo ""

echo -e "${YELLOW}步骤 3/10: 安装 MySQL${NC}"
# 设置 MySQL root 密码（非交互式）
debconf-set-selections <<< "mysql-server mysql-server/root_password password $MYSQL_ROOT_PASSWORD"
debconf-set-selections <<< "mysql-server mysql-server/root_password_again password $MYSQL_ROOT_PASSWORD"

apt-get install -y -qq mysql-server
systemctl start mysql
systemctl enable mysql

echo -e "${GREEN}✓ MySQL 安装完成${NC}"
echo ""

echo -e "${YELLOW}步骤 4/10: 配置 MySQL 数据库${NC}"
# 创建数据库和用户
mysql -uroot -p"$MYSQL_ROOT_PASSWORD" <<EOF
CREATE DATABASE IF NOT EXISTS $DB_NAME CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON $DB_NAME.* TO '$DB_USER'@'localhost';
FLUSH PRIVILEGES;
EOF

echo -e "${GREEN}✓ 数据库配置完成${NC}"
echo ""

echo -e "${YELLOW}步骤 5/10: 创建应用目录${NC}"
mkdir -p $APP_DIR
cd $APP_DIR

echo -e "${GREEN}✓ 应用目录创建完成${NC}"
echo ""

echo -e "${YELLOW}步骤 6/10: 创建 Python 虚拟环境${NC}"
python3 -m venv venv
source venv/bin/activate

echo -e "${GREEN}✓ 虚拟环境创建完成${NC}"
echo ""

echo -e "${YELLOW}步骤 7/10: 安装 Python 依赖${NC}"
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo -e "${GREEN}✓ Python 依赖安装完成${NC}"
echo ""

echo -e "${YELLOW}步骤 8/10: 配置环境变量${NC}"
cat > .env <<EOF
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=$(openssl rand -hex 32)

# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD

# JWT Configuration
JWT_SECRET_KEY=$(openssl rand -hex 32)
JWT_ACCESS_TOKEN_EXPIRES=3600

# Application Configuration
DEBUG=False
TESTING=False
EOF

echo -e "${GREEN}✓ 环境变量配置完成${NC}"
echo ""

echo -e "${YELLOW}步骤 9/10: 初始化数据库${NC}"
python3 init_db.py

echo -e "${GREEN}✓ 数据库初始化完成${NC}"
echo ""

echo -e "${YELLOW}步骤 10/10: 配置 Nginx 和 Supervisor${NC}"

# 配置 Nginx
cat > /etc/nginx/sites-available/$APP_NAME <<'NGINX_EOF'
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /opt/financial-management-system/static;
        expires 30d;
    }
}
NGINX_EOF

# 启用站点
ln -sf /etc/nginx/sites-available/$APP_NAME /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

# 配置 Supervisor
cat > /etc/supervisor/conf.d/$APP_NAME.conf <<EOF
[program:$APP_NAME]
command=/opt/$APP_NAME/venv/bin/gunicorn -w 4 -b 127.0.0.1:$APP_PORT run:app
directory=/opt/$APP_NAME
user=root
autostart=true
autorestart=true
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/$APP_NAME.err.log
stdout_logfile=/var/log/$APP_NAME.out.log
environment=PATH="/opt/$APP_NAME/venv/bin"
EOF

# 安装 Gunicorn
pip install gunicorn -q

# 重启 Supervisor
supervisorctl reread
supervisorctl update
supervisorctl start $APP_NAME

echo -e "${GREEN}✓ Nginx 和 Supervisor 配置完成${NC}"
echo ""

echo -e "${YELLOW}配置防火墙${NC}"
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
echo "y" | ufw enable

echo -e "${GREEN}✓ 防火墙配置完成${NC}"
echo ""

echo "=========================================="
echo -e "${GREEN}部署完成！${NC}"
echo "=========================================="
echo ""
echo "访问信息："
echo "  URL: http://154.26.178.81"
echo "  默认账户: admin"
echo "  默认密码: admin123"
echo ""
echo "数据库信息："
echo "  MySQL Root 密码: $MYSQL_ROOT_PASSWORD"
echo "  数据库名: $DB_NAME"
echo "  数据库用户: $DB_USER"
echo "  数据库密码: $DB_PASSWORD"
echo ""
echo "管理命令："
echo "  查看应用状态: supervisorctl status $APP_NAME"
echo "  重启应用: supervisorctl restart $APP_NAME"
echo "  查看日志: tail -f /var/log/$APP_NAME.out.log"
echo "  查看错误日志: tail -f /var/log/$APP_NAME.err.log"
echo ""
echo "=========================================="
