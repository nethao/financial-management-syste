# 项目设置脚本（Windows PowerShell）

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "财务管理系统 - 项目设置" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# 检查 Python 是否安装
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python 版本: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "错误: Python 未安装" -ForegroundColor Red
    Write-Host "请先安装 Python 3.8 或更高版本" -ForegroundColor Red
    exit 1
}
Write-Host ""

# 创建虚拟环境
Write-Host "步骤 1: 创建虚拟环境..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "虚拟环境已存在，跳过创建" -ForegroundColor Gray
} else {
    python -m venv venv
    Write-Host "✓ 虚拟环境已创建" -ForegroundColor Green
}
Write-Host ""

# 激活虚拟环境
Write-Host "步骤 2: 激活虚拟环境..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
Write-Host "✓ 虚拟环境已激活" -ForegroundColor Green
Write-Host ""

# 升级 pip
Write-Host "步骤 3: 升级 pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
Write-Host "✓ pip 已升级" -ForegroundColor Green
Write-Host ""

# 安装依赖
Write-Host "步骤 4: 安装依赖包..." -ForegroundColor Yellow
pip install -r requirements.txt
Write-Host "✓ 依赖包已安装" -ForegroundColor Green
Write-Host ""

# 创建 .env 文件
Write-Host "步骤 5: 创建环境变量文件..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host ".env 文件已存在，跳过创建" -ForegroundColor Gray
} else {
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env 文件已创建（请编辑此文件配置数据库连接）" -ForegroundColor Green
}
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✓ 项目设置完成！" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步：" -ForegroundColor Yellow
Write-Host "1. 编辑 .env 文件，配置数据库连接信息"
Write-Host "2. 运行 'python init_db.py' 初始化数据库"
Write-Host "3. 运行 'python run.py' 启动应用"
Write-Host "4. 运行 'pytest' 执行测试"
Write-Host ""
