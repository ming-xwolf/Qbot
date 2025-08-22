#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版 BOLL 策略
使用本地数据，避免网络接口问题
"""

import backtrader as bt
import pandas as pd
import os
from datetime import datetime


class SimpleBollStrategy(bt.Strategy):
    """简化版 BOLL 策略"""
    
    params = (
        ('period', 20),      # BOLL 指标周期
        ('devfactor', 2),    # 标准差倍数
        ('printlog', True),  # 是否打印日志
    )
    
    def __init__(self):
        # 计算 BOLL 指标
        self.boll = bt.indicators.BollingerBands(
            self.data.close, 
            period=self.params.period,
            devfactor=self.params.devfactor
        )
        
        # 记录交易次数
        self.trade_count = 0
        self.order = None
        
    def next(self):
        """每个交易日执行一次"""
        if self.order:
            return
            
        if not self.position:  # 没有持仓
            # 价格跌破下轨时买入
            if self.data.close[0] < self.boll.lines.bot[0]:
                self.order = self.buy()
                self.trade_count += 1
                self.log(f"买入信号: 价格={self.data.close[0]:.2f}, 下轨={self.boll.lines.bot[0]:.2f}")
        
        else:  # 有持仓
            # 价格突破上轨时卖出
            if self.data.close[0] > self.boll.lines.top[0]:
                self.order = self.sell()
                self.trade_count += 1
                self.log(f"卖出信号: 价格={self.data.close[0]:.2f}, 上轨={self.boll.lines.top[0]:.2f}")
    
    def log(self, txt, dt=None):
        """日志函数"""
        if self.params.printlog:
            dt = dt or self.data.datetime.date(0)
            print(f"{dt.isoformat()}, {txt}")
    
    def notify_order(self, order):
        """订单状态通知"""
        if order.status in [order.Submitted, order.Accepted]:
            return
            
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f"买入执行: 价格={order.executed.price:.2f}, 数量={order.executed.size}")
            else:
                self.log(f"卖出执行: 价格={order.executed.price:.2f}, 数量={order.executed.size}")
                
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log("订单执行失败")
            
        self.order = None
    
    def notify_trade(self, trade):
        """交易完成通知"""
        if trade.isclosed:
            self.log(f"交易完成: 毛收益={trade.pnl:.2f}, 净收益={trade.pnlcomm:.2f}")
    
    def stop(self):
        """策略结束时调用"""
        self.log(f"策略执行完成，总交易次数: {self.trade_count}")


def load_local_data():
    """加载本地 CSV 数据"""
    try:
        # 尝试多个可能的路径
        possible_paths = [
            os.path.join(os.path.dirname(__file__), "../docs/tutorials_code/01.begin/600519.csv"),
            os.path.join(os.path.dirname(__file__), "../../docs/tutorials_code/01.begin/600519.csv"),
            "docs/tutorials_code/01.begin/600519.csv"
        ]
        
        csv_path = None
        for path in possible_paths:
            if os.path.exists(path):
                csv_path = path
                break
        
        if csv_path is None:
            print("❌ 未找到本地数据文件")
            return None
        
        print(f"✅ 找到数据文件: {csv_path}")
        
        # 读取数据
        df = pd.read_csv(csv_path)
        print(f"✅ 成功读取 {len(df)} 条记录")
        
        # 数据预处理
        df["trade_date"] = pd.to_datetime(df["trade_date"].astype(str))
        df = df.set_index("trade_date").sort_index()
        
        # 重命名列
        df = df.rename(columns={"vol": "volume"})
        
        # 确保数值列类型正确
        numeric_columns = ["open", "high", "low", "close", "volume"]
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 删除 NaN 行
        df = df.dropna()
        
        # 确保列顺序正确
        df = df[["open", "high", "low", "close", "volume"]]
        df["openinterest"] = 0
        
        print(f"✅ 数据处理完成，最终数据量: {len(df)} 条")
        print(f"时间范围: {df.index.min()} 至 {df.index.max()}")
        
        return df
        
    except Exception as e:
        print(f"❌ 加载本地数据时出错: {e}")
        return None


def run_backtest():
    """运行回测"""
    print("=" * 60)
    print("简化版 BOLL 策略回测")
    print("=" * 60)
    
    # 加载数据
    df = load_local_data()
    if df is None:
        print("无法获取数据，程序退出")
        return
    
    # 创建回测引擎
    cerebro = bt.Cerebro()
    
    # 添加策略
    cerebro.addstrategy(SimpleBollStrategy, period=20, devfactor=2, printlog=True)
    
    # 准备数据
    start_date = df.index.min()
    end_date = df.index.max()
    
    data = bt.feeds.PandasData(
        dataname=df,
        fromdate=start_date,
        todate=end_date
    )
    
    # 添加数据到引擎
    cerebro.adddata(data)
    
    # 设置初始资金
    initial_cash = 100000.0
    cerebro.broker.setcash(initial_cash)
    
    # 设置手续费（万分之一）
    cerebro.broker.setcommission(commission=0.0001)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    
    print(f"初始资金: {initial_cash:,.2f}")
    print(f"回测期间: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    print("-" * 60)
    
    try:
        # 运行回测
        print("开始回测...")
        results = cerebro.run()
        strategy = results[0]
        
        # 输出回测结果
        final_value = cerebro.broker.getvalue()
        total_return = final_value - initial_cash
        return_rate = (total_return / initial_cash) * 100
        
        print("-" * 60)
        print("回测结果:")
        print(f"最终资金: {final_value:,.2f}")
        print(f"总收益: {total_return:,.2f}")
        print(f"收益率: {return_rate:.2f}%")
        
        # 输出分析器结果
        sharpe_ratio = strategy.analyzers.sharpe.get_analysis()
        returns_analysis = strategy.analyzers.returns.get_analysis()
        drawdown_analysis = strategy.analyzers.drawdown.get_analysis()
        
        if 'sharperatio' in sharpe_ratio:
            sharpe_value = sharpe_ratio['sharperatio']
            if hasattr(sharpe_value, '__float__'):
                print(f"夏普比率: {float(sharpe_value):.4f}")
            else:
                print(f"夏普比率: {sharpe_value}")
        
        if 'rtot' in returns_analysis:
            rtot_value = returns_analysis['rtot']
            if hasattr(rtot_value, '__float__'):
                print(f"年化收益率: {float(rtot_value):.4f}")
            else:
                print(f"年化收益率: {rtot_value}")
        
        if 'max' in drawdown_analysis:
            max_drawdown = drawdown_analysis['max']
            if hasattr(max_drawdown, '__float__'):
                print(f"最大回撤: {float(max_drawdown):.4f}")
            elif hasattr(max_drawdown, 'drawdown'):
                print(f"最大回撤: {float(max_drawdown['drawdown']):.2f}%")
                print(f"回撤持续期: {max_drawdown['len']} 天")
            else:
                print(f"最大回撤: {max_drawdown}")
        
        print("-" * 60)
        
        # 绘制结果
        print("正在生成图表...")
        cerebro.plot(style='candlestick', barup='red', bardown='green')
        
    except Exception as e:
        print(f"❌ 回测过程中出错: {e}")
        print("请检查数据格式和策略逻辑")


if __name__ == "__main__":
    run_backtest()
