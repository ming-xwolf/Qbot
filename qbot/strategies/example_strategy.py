#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
策略名称: 示例策略 - 展示如何使用 get_stock_data.py
作者: Qbot Team
创建时间: 2024
"""

import backtrader as bt
import pandas as pd
import numpy as np
from datetime import datetime
from get_stock_data import get_strategy_data

class ExampleStrategy(bt.Strategy):
    """
    示例策略 - 展示标准策略结构
    """
    params = (
        ('sma_period', 20),      # 简单移动平均周期
        ('rsi_period', 14),      # RSI周期
        ('rsi_oversold', 30),    # RSI超卖阈值
        ('rsi_overbought', 70),  # RSI超买阈值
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
        self.buy_order = None
        self.sell_order = None
        
        # 技术指标
        self.sma = bt.indicators.SimpleMovingAverage(self.dataclose, period=self.p.sma_period)
        self.rsi = bt.indicators.RSI(self.dataclose, period=self.p.rsi_period)
        
        # 交叉信号
        self.crossover = bt.indicators.CrossOver(self.dataclose, self.sma)
        
        # 记录交易
        self.trades = []
    
    def next(self):
        """主要策略逻辑"""
        # 检查是否有待处理的订单
        if self.buy_order or self.sell_order:
            return
        
        # 策略逻辑
        if not self.position:  # 没有持仓
            if self.should_buy():
                self.buy_order = self.buy(size=100)
                print(f"买入信号: 价格 {self.dataclose[0]:.2f}, RSI: {self.rsi[0]:.2f}")
                self.trades.append({
                    'date': self.datas[0].datetime.date(0),
                    'action': 'BUY',
                    'price': self.dataclose[0],
                    'rsi': self.rsi[0]
                })
        else:  # 有持仓
            if self.should_sell():
                self.sell_order = self.sell(size=self.position.size)
                print(f"卖出信号: 价格 {self.dataclose[0]:.2f}, RSI: {self.rsi[0]:.2f}")
                self.trades.append({
                    'date': self.datas[0].datetime.date(0),
                    'action': 'SELL',
                    'price': self.dataclose[0],
                    'rsi': self.rsi[0]
                })
    
    def should_buy(self):
        """买入条件判断"""
        # 价格上穿移动平均线 且 RSI 超卖
        return (self.crossover > 0 and 
                self.rsi[0] < self.p.rsi_oversold and
                self.dataclose[0] > self.sma[0])
    
    def should_sell(self):
        """卖出条件判断"""
        # 价格下穿移动平均线 或 RSI 超买
        return (self.crossover < 0 or 
                self.rsi[0] > self.p.rsi_overbought or
                self.dataclose[0] < self.sma[0] * 0.95)  # 5%止损
    
    def stop(self):
        """策略结束时调用"""
        print(f"\n策略执行完成!")
        print(f"总交易次数: {len(self.trades)}")
        if self.trades:
            print("交易记录:")
            for trade in self.trades:
                print(f"  {trade['date']}: {trade['action']} @ {trade['price']:.2f} (RSI: {trade['rsi']:.2f})")

def demonstrate_data_functions():
    """演示不同的数据获取函数"""
    print("=== 数据获取函数演示 ===\n")
    
    # 1. 使用默认 akshare 数据源
    print("1. 使用 akshare 获取数据:")
    df1 = get_strategy_data("600018", "20230101", "20231231", "akshare")
    if df1 is not None:
        print(f"   成功获取 {len(df1)} 条数据")
        print(f"   数据列: {df1.columns.tolist()}")
        print(f"   日期范围: {df1.index.min()} 到 {df1.index.max()}\n")
    
    # 2. 使用 tushare_pro 数据源
    print("2. 使用 tushare_pro 获取数据:")
    df2 = get_strategy_data("600018", "20230101", "20231231", "tushare_pro")
    if df2 is not None:
        print(f"   成功获取 {len(df2)} 条数据")
        print(f"   数据列: {df2.columns.tolist()}")
        print(f"   日期范围: {df2.index.min()} 到 {df2.index.max()}\n")
    
    # 3. 使用 baostock 数据源
    print("3. 使用 baostock 获取数据:")
    df3 = get_strategy_data("600018", "20230101", "20231231", "baostock")
    if df3 is not None:
        print(f"   成功获取 {len(df3)} 条数据")
        print(f"   数据列: {df3.columns.tolist()}")
        print(f"   日期范围: {df3.index.min()} 到 {df3.index.max()}\n")

if __name__ == "__main__":
    # 演示数据获取函数
    demonstrate_data_functions()
    
    # 获取数据用于回测
    print("=== 开始策略回测 ===\n")
    dataframe = get_strategy_data("600018", "20230101", "20231231")
    
    if dataframe is None:
        print("无法获取数据，退出程序")
        exit(1)
    
    # 创建 Cerebro 引擎
    cerebro = bt.Cerebro()
    cerebro.addstrategy(ExampleStrategy)
    
    # 添加数据
    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)
    
    # 设置初始资金和手续费
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001)
    
    # 添加分析器
    cerebro.addanalyzer(btanalyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(btanalyzers.Returns, _name='returns')
    cerebro.addanalyzer(btanalyzers.DrawDown, _name='drawdown')
    
    # 运行回测
    print("运行回测...")
    results = cerebro.run()
    strat = results[0]
    
    # 输出结果
    print(f"\n=== 回测结果 ===")
    print(f"夏普比率: {strat.analyzers.sharpe.get_analysis()['sharperatio']:.4f}")
    print(f"总收益率: {strat.analyzers.returns.get_analysis()['rtot']:.4f}")
    print(f"最大回撤: {strat.analyzers.drawdown.get_analysis()['max']['drawdown']:.2f}%")
    
    # 绘制结果
    print("\n绘制结果...")
    cerebro.plot()
