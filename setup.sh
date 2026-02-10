#!/bin/bash
# 项目设置脚本（Linux/Mac）

echo "=========================================="
echo "财务管理系统 - 项目设置"
echo "=========================================="
echo ""

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: Python 3 未安装"
    echo "请先安装 Python 3.8 或更高版本"
    exit 1
fi

echo "✓ Python 版本: $(python3 --version)"
echo ""

# 创建虚拟环境
echo "步骤 1: 创建虚拟环境..."
if [ -d "venv" ]; then
    echo "虚拟环境已存在，跳过创建"
else
    python3 -m venv venv
    echo "✓ 虚拟环境已创建"
fi
echo ""

# 激活虚拟环境
echo "步骤 2: 激活虚拟环境..."
source venv/bin/activate
echo "✓ 虚拟环境已激活"
echo ""

# 升级 pip
echo "步骤 3: 升级 pip..."
pip install --upgrade pip
echo "✓ pip 已升级"
echo ""

# 安装依赖
echo "步骤 4: 安装依赖包..."
pip install -r requirements.txt
echo "✓ 依赖包已安装"
echo ""

# 创建 .env 文件
echo "步骤 5: 创建环境变量文件..."
if [ -f ".env" ]; then
    echo ".env 文件已存在，跳过创建"
else
    cp .env.example .env
    echo "✓ .env 文件已创建（请编辑此文件配置数据库连接）"
fi
echo ""

echo "=========================================="
echo "✓ 项目设置完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. 编辑 .env 文件，配置数据库连接信息"
echo "2. 运行 'python init_db.py' 初始化数据库"
echo "3. 运行 'python run.py' 启动应用"
echo "4. 运行 'pytest' 执行测试"
echo ""
