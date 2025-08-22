#!/bin/bash

# Qbot 快速启动脚本
# 适用于已经配置好环境的用户

set -e

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}启动Qbot项目...${NC}"

# 检查并激活conda环境
if [[ "$CONDA_DEFAULT_ENV" != "Qbot" ]]; then
    echo "激活Qbot虚拟环境..."
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate Qbot
fi

# 检查依赖
echo "检查关键依赖..."
python -c "import pandas, matplotlib, backtrader, easytrader" 2>/dev/null || {
    echo "依赖包不完整，请先运行 ./start_qbot.sh 进行完整安装"
    exit 1
}

# 启动项目
echo -e "${GREEN}启动Qbot...${NC}"
python main.py
