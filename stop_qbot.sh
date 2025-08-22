#!/bin/bash

# Qbot 项目停止脚本

set -e

# 颜色定义
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${YELLOW}正在停止Qbot项目...${NC}"

# 查找并终止Qbot进程
pids=$(ps aux | grep "python main.py" | grep -v grep | awk '{print $2}')

if [[ -z "$pids" ]]; then
    echo "未找到运行中的Qbot进程"
    exit 0
fi

echo "找到以下Qbot进程: $pids"

for pid in $pids; do
    echo "终止进程 $pid..."
    kill $pid
done

# 等待进程完全终止
sleep 2

# 检查是否还有进程在运行
remaining_pids=$(ps aux | grep "python main.py" | grep -v grep | awk '{print $2}')

if [[ -z "$remaining_pids" ]]; then
    echo -e "${GREEN}Qbot项目已成功停止${NC}"
else
    echo "强制终止剩余进程..."
    for pid in $remaining_pids; do
        kill -9 $pid
    done
    echo -e "${GREEN}所有Qbot进程已强制终止${NC}"
fi
