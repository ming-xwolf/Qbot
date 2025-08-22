#!/bin/bash

# Qbot 项目启动脚本
# 作者: AI Assistant
# 功能: 自动检查环境、安装依赖、启动项目

set -e  # 遇到错误时退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查是否为macOS
check_os() {
    if [[ "$OSTYPE" != "darwin"* ]]; then
        log_error "此脚本仅支持macOS系统"
        exit 1
    fi
    log_success "操作系统检查通过: macOS"
}

# 检查conda是否安装
check_conda() {
    if ! command -v conda &> /dev/null; then
        log_error "未找到conda，请先安装Miniconda或Anaconda"
        log_info "下载地址: https://docs.conda.io/en/latest/miniconda.html"
        exit 1
    fi
    log_success "conda已安装: $(conda --version)"
}

# 检查并创建Qbot虚拟环境
setup_conda_env() {
    local env_name="Qbot"
    
    if conda env list | grep -q "^${env_name} "; then
        log_info "虚拟环境 ${env_name} 已存在"
    else
        log_info "创建虚拟环境 ${env_name}..."
        conda create -n ${env_name} python=3.9 -y
        log_success "虚拟环境 ${env_name} 创建成功"
    fi
    
    # 激活环境
    log_info "激活虚拟环境 ${env_name}..."
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate ${env_name}
    
    if [[ "$CONDA_DEFAULT_ENV" == "$env_name" ]]; then
        log_success "虚拟环境 ${env_name} 激活成功"
    else
        log_error "虚拟环境激活失败"
        exit 1
    fi
}

# 配置pip镜像源
setup_pip_mirrors() {
    log_info "配置pip镜像源..."
    
    # 设置清华大学镜像源
    pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
    
    # 添加备用镜像源
    pip config set global.extra-index-url "https://mirrors.aliyun.com/pypi/simple/ https://pypi.doubanio.com/simple/"
    
    log_success "pip镜像源配置完成"
}

# 检查并安装系统依赖
install_system_deps() {
    log_info "检查系统依赖..."
    
    # 检查Homebrew
    if ! command -v brew &> /dev/null; then
        log_error "未找到Homebrew，请先安装"
        log_info "安装命令: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
    
    # 安装wxPython系统依赖
    if ! brew list | grep -q "wxpython"; then
        log_info "安装wxPython系统依赖..."
        brew install wxpython
        log_success "wxPython系统依赖安装完成"
    else
        log_info "wxPython系统依赖已存在"
    fi
    
    # 安装ta-lib系统依赖
    if ! brew list | grep -q "ta-lib"; then
        log_info "安装ta-lib系统依赖..."
        brew install ta-lib
        log_success "ta-lib系统依赖安装完成"
    else
        log_info "ta-lib系统依赖已存在"
    fi
}

# 安装Python依赖包
install_python_deps() {
    log_info "安装Python依赖包..."
    
    # 先安装关键依赖
    log_info "安装关键依赖包..."
    pip install ta-lib wxPython matplotlib
    
    # 安装其他依赖
    log_info "安装其他依赖包..."
    pip install pandas backtrader backtrader_plotting scipy statsmodels quantstats \
                requests loguru binance-connector numpy pillow pykalman IPython \
                scikit-learn empyrical jupyter pyglet==1.5.0 tensorboard tensortrade \
                yfinance efinance akshare pandas_datareader easytrader
    
    log_success "Python依赖包安装完成"
}

# 检查项目文件
check_project_files() {
    log_info "检查项目文件..."
    
    if [[ ! -f "main.py" ]]; then
        log_error "未找到main.py文件"
        exit 1
    fi
    
    if [[ ! -f "requirements.txt" ]]; then
        log_warning "未找到requirements.txt文件"
    fi
    
    log_success "项目文件检查通过"
}

# 启动项目
start_project() {
    log_info "启动Qbot项目..."
    log_info "项目将在后台运行，可以通过http://localhost:8800/tree访问知识库"
    
    # 启动项目
    python main.py &
    local pid=$!
    
    log_success "Qbot项目已启动 (PID: $pid)"
    log_info "使用 'kill $pid' 可以停止项目"
    log_info "或者使用 'ps aux | grep main.py' 查看进程状态"
    
    # 等待几秒让项目完全启动
    sleep 3
    
    # 检查项目是否成功启动
    if ps -p $pid > /dev/null; then
        log_success "项目启动成功！"
        log_info "GUI界面应该已经显示"
        log_info "知识库地址: http://localhost:8800/tree"
    else
        log_error "项目启动失败"
        exit 1
    fi
}

# 主函数
main() {
    echo "=========================================="
    echo "           Qbot 项目启动脚本"
    echo "=========================================="
    echo
    
    # 执行各个步骤
    check_os
    check_conda
    setup_conda_env
    setup_pip_mirrors
    install_system_deps
    install_python_deps
    check_project_files
    start_project
    
    echo
    echo "=========================================="
    echo "           启动完成！"
    echo "=========================================="
    echo "项目已成功启动，您可以："
    echo "1. 使用GUI界面进行策略回测"
    echo "2. 查看和编辑交易策略"
    echo "3. 访问知识库: http://localhost:8800/tree"
    echo "4. 进行模拟交易测试"
    echo
    echo "如需停止项目，请使用 Ctrl+C 或查找进程ID后终止"
}

# 错误处理
trap 'log_error "脚本执行失败，请检查错误信息"; exit 1' ERR

# 执行主函数
main "$@"
