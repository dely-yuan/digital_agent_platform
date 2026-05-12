.PHONY: help install run run-prod test test-cov clean lint format check db-init

help:
	@echo "可用命令:"
	@echo "  make install    - 安装依赖"
	@echo "  make run        - 启动开发服务 (热重载)"
	@echo "  make run-prod   - 启动生产服务"
	@echo "  make test       - 运行测试"
	@echo "  make test-cov   - 运行测试并生成覆盖率报告"
	@echo "  make clean      - 清理临时文件"
	@echo "  make lint       - 语法检查"
	@echo "  make format     - 格式化代码"
	@echo "  make check      - 完整检查 (lint + test)"
	@echo "  make db-init    - 初始化数据库"

install:
	pip install -r requirements.txt

run:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

run-prod:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=app --cov-report=html --cov-report=term

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage

lint:
	python -m py_compile app/**/*.py tests/*.py

format:
	@echo "请安装 black: pip install black"
	black app/ tests/

check: lint test

db-init:
	python -c "from app.storage.db import init_db; import asyncio; asyncio.run(init_db())"