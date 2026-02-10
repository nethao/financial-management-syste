# Makefile for Financial Management System

.PHONY: help install test run clean init-db test-db format lint

help:
	@echo "财务管理系统 - 可用命令："
	@echo ""
	@echo "  make install    - 安装依赖包"
	@echo "  make init-db    - 初始化数据库"
	@echo "  make test-db    - 测试数据库连接"
	@echo "  make test       - 运行所有测试"
	@echo "  make run        - 启动应用"
	@echo "  make format     - 格式化代码"
	@echo "  make lint       - 检查代码风格"
	@echo "  make clean      - 清理临时文件"
	@echo ""

install:
	pip install --upgrade pip
	pip install -r requirements.txt

init-db:
	python init_db.py

test-db:
	python test_db_connection.py

test:
	pytest

test-unit:
	pytest tests/unit/

test-integration:
	pytest tests/integration/

test-property:
	pytest tests/property/

test-coverage:
	pytest --cov=app --cov-report=html --cov-report=term

run:
	python run.py

format:
	black app/ tests/

lint:
	flake8 app/ tests/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".hypothesis" -exec rm -rf {} +
	rm -rf htmlcov/
	rm -f .coverage
