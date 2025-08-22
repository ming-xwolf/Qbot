#!/bin/bash

# Qbot 项目状态检查脚本

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "=========================================="
echo "           Qbot 项目状态检查"
echo "=========================================="
echo

# 检查conda环境
echo -e "${BLUE}1. Conda环境检查:${NC}"
if [[ "$CONDA_DEFAULT_ENV" == "Qbot" ]]; then
    echo -e "  ${GREEN}✓ 当前使用Qbot虚拟环境${NC}"
else
    echo -e "  ${YELLOW}⚠ 当前不在Qbot虚拟环境中${NC}"
    echo "    当前环境: $CONDA_DEFAULT_ENV"
fi

# 检查Python版本
echo -e "\n${BLUE}2. Python环境检查:${NC}"
python_version=$(python --version 2>&1)
echo "  Python版本: $python_version"

# 检查关键依赖包
echo -e "\n${BLUE}3. 关键依赖包检查:${NC}"
deps=("pandas" "matplotlib" "backtrader" "easytrader" "ta-lib" "wxPython")
missing_deps=()

for dep in "${deps[@]}"; do
    if python -c "import $dep" 2>/dev/null; then
        echo -e "  ${GREEN}✓ $dep${NC}"
    else
        echo -e "  ${RED}✗ $dep${NC}"
        missing_deps+=("$dep")
    fi
done

# 检查项目文件
echo -e "\n${BLUE}4. 项目文件检查:${NC}"
if [[ -f "main.py" ]]; then
    echo -e "  ${GREEN}✓ main.py${NC}"
else
    echo -e "  ${RED}✗ main.py${NC}"
fi

if [[ -f "requirements.txt" ]]; then
    echo -e "  ${GREEN}✓ requirements.txt${NC}"
else
    echo -e "  ${RED}✗ requirements.txt${NC}"
fi

# 检查运行状态
echo -e "\n${BLUE}5. 运行状态检查:${NC}"
pids=$(ps aux | grep "python main.py" | grep -v grep | awk '{print $2}')

if [[ -z "$pids" ]]; then
    echo -e "  ${YELLOW}⚠ Qbot项目未运行${NC}"
else
    echo -e "  ${GREEN}✓ Qbot项目正在运行${NC}"
    echo "    进程ID: $pids"
    
    # 检查端口
    if lsof -i :8800 >/dev/null 2>&1; then
        echo -e "  ${GREEN}✓ 知识库服务运行在端口8800${NC}"
        echo "    访问地址: http://localhost:8800/tree"
    else
        echo -e "  ${YELLOW}⚠ 知识库服务未运行${NC}"
    fi
fi

# 总结
echo -e "\n=========================================="
echo "                检查总结"
echo "=========================================="

if [[ ${#missing_deps[@]} -eq 0 ]] && [[ -f "main.py" ]]; then
    echo -e "${GREEN}✓ 环境配置完整，可以启动项目${NC}"
    echo "  使用命令: ./quick_start.sh"
else
    if [[ ${#missing_deps[@]} -gt 0 ]]; then
        echo -e "${YELLOW}⚠ 缺少依赖包: ${missing_deps[*]}${NC}"
        echo "  请运行: ./start_qbot.sh"
    fi
    
    if [[ ! -f "main.py" ]]; then
        echo -e "${RED}✗ 缺少main.py文件${NC}"
    fi
fi

if [[ -z "$pids" ]]; then
    echo -e "${YELLOW}⚠ 项目未运行${NC}"
    echo "  启动命令: ./quick_start.sh"
else
    echo -e "${GREEN}✓ 项目正在运行${NC}"
    echo "  停止命令: ./stop_qbot.sh"
fi
