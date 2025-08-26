#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
策略名称: 低估股票筛选策略 (Qbot版本)
作者: Charmve (重构为 Backtrader 版本)
创建时间: 2023-05-13
重构时间: 2025-08-26
描述: 基于基本面指标的低估股票筛选策略

选股条件:
1. 市净率小于2
2. 负债比例高于市场平均值
3. 企业的流动资产至少是流动负债的1.2倍
4. 每年四次调仓，即在1/4/7/10月调仓
5. 可加入止损(十天HS300跌幅达10%清仓)
"""

import backtrader as bt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from get_stock_data import get_strategy_data

class UndervaluedStockPickingStrategy(bt.Strategy):
    """
    低估股票筛选策略
    """
    params = (
        ('pb_threshold', 2.0),           # 市净率阈值
        ('current_ratio_threshold', 1.2), # 流动比率阈值
        ('max_stocks', 10),              # 最大持仓数量
        ('rebalance_months', [1, 4, 7, 10]), # 调仓月份
        ('stop_loss_threshold', 0.1),    # 止损阈值 (10%)
        ('stop_loss_period', 10),        # 止损观察期
    )
    
    def __init__(self):
        """初始化策略"""
        # 数据线
        self.dataclose = self.datas[0].close
        self.datahigh = self.datas[0].high
        self.datalow = self.datas[0].low
        self.dataopen = self.datas[0].open
        self.datavolume = self.datas[0].volume
        
        # 订单跟踪
        self.order = None
        self.buy_orders = []
        self.sell_orders = []
        
        # 技术指标
        self.sma = bt.indicators.SimpleMovingAverage(self.dataclose, period=20)
        self.rsi = bt.indicators.RelativeStrengthIndex(period=14)
        
        # 策略状态
        self.last_rebalance_month = None
        self.stock_list = []
        self.position_sizes = {}
        
        # 模拟基本面数据（实际应用中需要从数据库获取）
        self.fundamental_data = self._generate_mock_fundamentals()
        
    def _generate_mock_fundamentals(self):
        """生成模拟基本面数据"""
        # 模拟股票代码列表
        stock_codes = ['600000', '600036', '600519', '000001', '000002', '000858', '002415', '002594', '300059', '300750']
        
        fundamental_data = {}
        for code in stock_codes:
            fundamental_data[code] = {
                'pb_ratio': np.random.uniform(0.5, 3.0),           # 市净率
                'debt_ratio': np.random.uniform(0.3, 0.8),         # 负债比率
                'current_ratio': np.random.uniform(1.0, 2.5),      # 流动比率
                'roe': np.random.uniform(0.05, 0.25),              # 净资产收益率
                'pe_ratio': np.random.uniform(8, 25)               # 市盈率
            }
        
        return fundamental_data
    
    def _check_stocks(self):
        """选股逻辑"""
        selected_stocks = []
        
        for code, data in self.fundamental_data.items():
            # 条件1: 市净率小于2
            if data['pb_ratio'] < self.p.pb_threshold:
                # 条件2: 流动比率大于1.2
                if data['current_ratio'] > self.p.current_ratio_threshold:
                    # 条件3: 负债比率高于市场平均值（这里简化为固定阈值）
                    if data['debt_ratio'] > 0.5:  # 市场平均负债比率
                        selected_stocks.append(code)
        
        # 按ROE排序，选择前N只股票
        selected_stocks = sorted(
            selected_stocks, 
            key=lambda x: self.fundamental_data[x]['roe'], 
            reverse=True
        )[:self.p.max_stocks]
        
        return selected_stocks
    
    def _check_stop_loss(self):
        """检查止损条件"""
        if len(self.dataclose) < self.p.stop_loss_period:
            return False
        
        # 计算过去N天的跌幅
        start_price = self.dataclose[-self.p.stop_loss_period]
        current_price = self.dataclose[0]
        decline_rate = (start_price - current_price) / start_price
        
        return decline_rate >= self.p.stop_loss_threshold
    
    def next(self):
        """主要策略逻辑"""
        # 检查是否有待处理的订单
        if self.order or self.buy_orders or self.sell_orders:
            return
        
        current_month = self.data.datetime.date(0).month
        
        # 检查是否需要调仓
        if current_month in self.p.rebalance_months and current_month != self.last_rebalance_month:
            self.log(f"调仓月份: {current_month}，开始重新选股...")
            
            # 获取新的股票列表
            new_stock_list = self._check_stocks()
            self.log(f"选股结果: {new_stock_list}")
            
            # 卖出不在新列表中的股票（简化处理）
            if self.position:
                self.log("卖出当前持仓")
                self.sell_order = self.sell()
                self.sell_orders.append(self.sell_order)
            
            # 更新股票列表
            self.stock_list = new_stock_list
            self.last_rebalance_month = current_month
            
            # 计算每只股票的仓位大小
            if self.stock_list:
                cash_per_stock = self.broker.getcash() / len(self.stock_list)
                for stock in self.stock_list:
                    self.position_sizes[stock] = cash_per_stock
        
        # 检查止损条件
        if self._check_stop_loss():
            self.log("触发止损条件，清仓所有持仓")
            if self.position:
                self.sell_order = self.sell()
                self.sell_orders.append(self.sell_order)
            return
        
        # 买入逻辑（简化版本，只买入当前数据对应的股票）
        if self.stock_list and not self.position:
            # 这里简化处理，只买入当前数据对应的股票
            cash_amount = self.broker.getcash() * 0.95  # 使用95%的现金
            if cash_amount > 0:
                current_price = self.dataclose[0]
                shares = int(cash_amount / current_price)
                if shares > 0:
                    self.log(f"买入股票: 数量: {shares}, 价格: {current_price:.2f}")
                    self.buy_order = self.buy(size=shares)
                    self.buy_orders.append(self.buy_order)
    
    def log(self, txt, dt=None):
        """日志函数"""
        dt = dt or self.data.datetime.date(0)
        print(f'{dt.isoformat()}, {txt}')
    
    def notify_order(self, order):
        """订单状态通知"""
        if order.status in [order.Submitted, order.Accepted]:
            return
        
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'买入执行: 价格 {order.executed.price:.2f}, 成本 {order.executed.value:.2f}, 手续费 {order.executed.comm:.2f}')
            else:
                self.log(f'卖出执行: 价格 {order.executed.price:.2f}, 成本 {order.executed.value:.2f}, 手续费 {order.executed.comm:.2f}')
        
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('订单取消/保证金不足/拒绝')
        
        # 清理订单列表
        if order in self.buy_orders:
            self.buy_orders.remove(order)
        if order in self.sell_orders:
            self.sell_orders.remove(order)
    
    def notify_trade(self, trade):
        """交易完成通知"""
        if not trade.isclosed:
            return
        
        self.log(f'交易完成, 毛利润 {trade.pnl:.2f}, 净利润 {trade.pnlcomm:.2f}')
    
    def stop(self):
        """策略结束"""
        self.log(f'策略结束, 最终资金 {self.broker.getvalue():.2f}')

def get_data_for_strategy(code, start="20200101", end="20231231"):
    """为策略获取数据"""
    try:
        return get_strategy_data(code, start, end, "akshare")
    except Exception as e:
        print(f"获取数据失败: {e}，使用模拟数据")
        # 生成模拟数据作为备选
        dates = pd.date_range(start=start, end=end, freq='D')
        df = pd.DataFrame({
            'open': np.random.uniform(10, 20, len(dates)),
            'high': np.random.uniform(20, 25, len(dates)),
            'low': np.random.uniform(5, 15, len(dates)),
            'close': np.random.uniform(10, 20, len(dates)),
            'volume': np.random.uniform(1000000, 5000000, len(dates)),
            'openinterest': 0
        }, index=dates)
        return df

if __name__ == "__main__":
    # 获取数据（这里使用单只股票作为示例）
    print("正在获取股票数据...")
    dataframe = get_data_for_strategy("600000")
    
    if dataframe is None:
        print("无法获取数据，程序退出")
        exit(1)
    
    print(f"数据获取成功，数据量: {len(dataframe)} 条")
    
    # 创建 Cerebro 引擎
    cerebro = bt.Cerebro()
    cerebro.addstrategy(UndervaluedStockPickingStrategy)
    
    # 添加数据
    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)
    
    # 设置初始资金和手续费
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    
    # 运行回测
    print('开始回测...')
    results = cerebro.run()
    strat = results[0]
    
    # 输出结果
    print(f"夏普比率: {strat.analyzers.sharpe.get_analysis()['sharperatio']:.4f}")
    print(f"总收益率: {strat.analyzers.returns.get_analysis()['rtot']:.4f}")
    print(f"最大回撤: {strat.analyzers.drawdown.get_analysis()['max']['drawdown']:.4f}")
    
    # 绘制结果
    cerebro.plot()
