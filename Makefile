# Qbot 项目 Makefile
# 提供便捷的命令别名

.PHONY: help install start stop status clean check

# 默认目标
help:
	@echo "Qbot 项目管理命令:"
	@echo ""
	@echo "  make install  - 完整环境配置和依赖安装"
	@echo "  make start    - 快速启动项目"
	@echo "  make stop     - 停止项目"
	@echo "  make status   - 检查项目状态"
	@echo "  make check    - 检查环境状态"
	@echo "  make clean    - 清理临时文件"
	@echo "  make help     - 显示此帮助信息"
	@echo ""

# 完整安装
install:
	@echo "开始完整环境配置..."
	@./start_qbot.sh

# 启动项目
start:
	@echo "启动Qbot项目..."
	@./quick_start.sh

# 停止项目
stop:
	@echo "停止Qbot项目..."
	@./stop_qbot.sh

# 检查状态
status:
	@echo "检查项目状态..."
	@./check_status.sh

# 检查环境
check:
	@echo "检查环境状态..."
	@./check_status.sh

# 清理
clean:
	@echo "清理临时文件..."
	@find . -name "*.pyc" -delete
	@find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	@find . -name "*.log" -delete
	@echo "清理完成"

# 安装依赖（仅Python包）
install-deps:
	@echo "安装Python依赖包..."
	@pip install -r requirements.txt

# 更新依赖
update-deps:
	@echo "更新Python依赖包..."
	@pip install --upgrade -r requirements.txt

# 创建环境
create-env:
	@echo "创建Qbot虚拟环境..."
	@conda create -n Qbot python=3.9 -y

# 激活环境
activate-env:
	@echo "激活Qbot虚拟环境..."
	@conda activate Qbot

# 显示环境信息
env-info:
	@echo "当前环境信息:"
	@conda info --envs
	@echo ""
	@echo "当前Python版本:"
	@python --version
	@echo ""
	@echo "当前pip版本:"
	@pip --version
