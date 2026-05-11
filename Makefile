.PHONY: help install run test clean lint format

help:
	@echo "可用命令:"
	@echo "  make install    - 安装依赖"
	@echo "  make run        - 启动服务"
	@echo "  make test       - 运行测试"
	@echo "  make clean      - 清理临时文件"
	@echo "  make lint       - 代码检查"
	@echo "  make format     - 格式化代码"

install:
	pip install -r requirements.txt

run:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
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