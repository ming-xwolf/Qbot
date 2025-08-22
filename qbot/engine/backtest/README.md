# 回测策略使用说明

本目录包含了多个用于测试的回测策略，支持 Tushare Pro 接口和本地数据。

## 文件说明

### 1. 测试文件
- `test_tushare_pro.py` - 测试 Tushare Pro 接口是否正常工作
- `simple_buy_hold_demo.py` - 简单的买入并持有策略
- `simple_sma_cross_demo.py` - 双均线交叉策略（推荐）

### 2. 原有文件
- `backtest_base.py` - 基础回测策略模板
- `macd_bt.py` - MACD 策略示例
- `sma_cross_strategy_bt.py` - 已修复的均线交叉策略

### 3. 新增策略文件
- `simple_boll_strategy.py` - 简化版 BOLL 策略（使用本地数据）

## 使用方法

### 第一步：测试接口
```bash
cd qbot/engine/backtest/
python test_tushare_pro.py
```

如果看到 "✓ Tushare Pro 接口测试完成，接口工作正常！" 说明配置成功。

### 第二步：运行策略回测

#### 选项1：双均线交叉策略（推荐）
```bash
python simple_sma_cross_demo.py
```

这个策略会：
- 使用 Tushare Pro 获取平安银行(000001.SZ)的数据
- 实现5日和20日均线交叉策略
- 金叉买入，死叉卖出
- 显示详细的回测结果和图表

#### 选项2：BOLL 策略（推荐）
```bash
python simple_boll_strategy.py
```

这个策略会：
- 使用本地 CSV 数据（600519.csv）
- 实现布林带策略：价格跌破下轨买入，突破上轨卖出
- 显示详细的交易记录和回测结果

#### 选项3：买入并持有策略
```bash
python simple_buy_hold_demo.py
```

这个策略会：
- 使用本地 CSV 数据（600519.csv）
- 第一天买入，之后保持仓位
- 显示策略收益对比

#### 选项4：使用原有策略
```bash
# 修复后的 BOLL 策略
python boll_strategy_bt.py

# 修复后的均线交叉策略
python sma_cross_strategy_bt.py
```

### 第三步：测试数据格式（如果遇到问题）
```bash
cd qbot/strategies/
python test_boll_data.py
```

这个脚本会：
- 测试 AKShare 数据获取
- 验证数据处理流程
- 检查本地数据可用性

## 策略参数调整

### 修改股票代码
在 `simple_sma_cross_demo.py` 中修改：
```python
stock_code = "000001.SZ"  # 改为你想要的股票代码
```

### 修改回测时间
```python
start_date = "2022-01-01"  # 开始日期
end_date = "2023-12-31"    # 结束日期
```

### 修改均线周期
```python
params = (
    ('fast_period', 5),   # 快速均线周期
    ('slow_period', 20),  # 慢速均线周期
)
```

### 修改 BOLL 参数
在 `simple_boll_strategy.py` 中修改：
```python
cerebro.addstrategy(SimpleBollStrategy, 
    period=20,        # BOLL 指标周期
    devfactor=2,      # 标准差倍数
    printlog=True     # 是否打印日志
)
```

### 修改初始资金
```python
initial_cash = 100000.0  # 初始资金
```

## 数据源说明

### Tushare Pro 接口
- 需要有效的 token（已在代码中配置）
- 支持实时和历史数据
- 数据质量较高，适合生产环境

### 本地 CSV 数据
- 使用仓库自带的示例数据
- 无需网络连接
- 适合快速测试和演示

### AKShare 接口
- 免费的数据接口
- 支持 A 股历史数据
- 数据质量良好，适合回测

## 常见问题

### 1. 导入错误
确保已安装必要的包：
```bash
pip install pandas matplotlib backtrader tushare akshare
```

### 2. 数据类型错误
如果遇到 "must be real number, not str" 错误：
- 运行 `test_boll_data.py` 检查数据格式
- 确保所有价格和成交量列都是数值类型
- 检查数据中是否包含 NaN 值

### 3. Tushare 接口错误
- 检查 token 是否有效
- 确认网络连接正常
- 查看是否有调用频率限制

### 4. 图表显示问题
- 确保 matplotlib 后端配置正确
- 在服务器环境中可能需要设置 `matplotlib.use('Agg')`

### 5. 数据格式问题
如果使用自己的 CSV 数据，确保包含以下列：
- `open` - 开盘价
- `high` - 最高价
- `low` - 最低价
- `close` - 收盘价
- `volume` - 成交量
- 日期列（会被设置为索引）

## 策略扩展

基于现有代码，你可以轻松创建新的策略：

1. 继承 `bt.Strategy` 类
2. 实现 `__init__` 和 `next` 方法
3. 在 `__init__` 中定义指标
4. 在 `next` 中实现交易逻辑

示例：
```python
class MyStrategy(bt.Strategy):
    def __init__(self):
        self.rsi = bt.indicators.RSI(period=14)
    
    def next(self):
        if not self.position:
            if self.rsi[0] < 30:
                self.buy()
        else:
            if self.rsi[0] > 70:
                self.sell()
```

## 故障排除

### 如果遇到数据类型错误：
1. 运行 `test_boll_data.py` 诊断问题
2. 检查数据源是否正常
3. 确认数据预处理步骤正确

### 如果网络数据获取失败：
1. 检查网络连接
2. 验证 API token 有效性
3. 使用本地数据作为备选方案

### 如果策略运行失败：
1. 检查数据完整性
2. 验证策略逻辑
3. 查看错误日志

## 注意事项

1. **回测结果仅供参考**：实际交易中需要考虑更多因素
2. **数据质量**：确保使用高质量的历史数据
3. **手续费**：代码中已设置合理的手续费率
4. **风险控制**：建议添加止损等风险控制机制
5. **参数优化**：可以通过网格搜索等方法优化策略参数

## 联系支持

如果遇到问题，请检查：
1. Python 环境和依赖包版本
2. Tushare token 有效性
3. 数据文件格式和路径
4. 网络连接状态
5. 运行测试脚本获取详细错误信息
