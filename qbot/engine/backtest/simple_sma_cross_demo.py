#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单均线交叉策略演示
使用 Tushare Pro 接口获取数据，实现双均线交叉策略
"""

import backtrader as bt
import pandas as pd
import tushare as ts
from datetime import datetime
import os


class SimpleSmaCrossStrategy(bt.Strategy):
    """简单双均线交叉策略"""
    
    params = (
        ('fast_period', 5),   # 快速均线周期
        ('slow_period', 20),  # 慢速均线周期
    )
    
    def __init__(self):
        # 计算快速和慢速移动平均线
        self.fast_sma = bt.indicators.SMA(
            self.data.close, 
            period=self.params.fast_period,
            plotname=f"{self.params.fast_period}日移动平均线"
        )
        self.slow_sma = bt.indicators.SMA(
            self.data.close, 
            period=self.params.slow_period,
            plotname=f"{self.params.slow_period}日移动平均线"
        )
        
        # 计算均线交叉信号
        self.crossover = bt.indicators.CrossOver(self.fast_sma, self.slow_sma)
        
        # 记录交易次数
        self.trade_count = 0
        
    def next(self):
        """每个交易日执行一次"""
        if not self.position:  # 没有持仓
            if self.crossover > 0:  # 金叉买入信号
                # 计算可买入的股票数量（使用95%的资金）
                cash = self.broker.getcash()
                price = self.data.close[0]
                size = int((cash * 0.95) / price)
                
                if size > 0:
                    self.buy(size=size)
                    self.trade_count += 1
                    print(f"买入信号: 价格={price:.2f}, 数量={size}, 日期={self.data.datetime.date(0)}")
        
        else:  # 有持仓
            if self.crossover < 0:  # 死叉卖出信号
                self.close()
                self.trade_count += 1
                print(f"卖出信号: 价格={self.data.close[0]:.2f}, 日期={self.data.datetime.date(0)}")
    
    def stop(self):
        """策略结束时调用"""
        print(f"策略执行完成，总交易次数: {self.trade_count}")


def get_tushare_data(ts_code, start_date, end_date):
    """使用 Tushare Pro 获取股票数据"""
    try:
        # 设置 Tushare Pro token
        ts.set_token('f11798770f32be905122f11c537f7e622f187a233d47c815b58d37b7')
        pro = ts.pro_api()
        
        print(f"正在获取 {ts_code} 的历史数据...")
        
        # 获取日线数据
        df = pro.daily(
            ts_code=ts_code, 
            start_date=start_date.replace('-', ''), 
            end_date=end_date.replace('-', '')
        )
        
        if df.empty:
            print(f"未获取到数据，请检查股票代码 {ts_code}")
            return None
        
        # 数据预处理
        df = df.rename(columns={
            'trade_date': 'date',
            'vol': 'volume'
        })
        
        # 转换日期格式
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date').sort_index()
        
        # 确保数据列顺序正确
        df = df[['open', 'high', 'low', 'close', 'volume']]
        
        # 添加 openinterest 列（backtrader 需要）
        df['openinterest'] = 0
        
        print(f"成功获取 {len(df)} 条数据记录")
        return df
        
    except Exception as e:
        print(f"获取 Tushare 数据时出错: {e}")
        return None


def get_local_data():
    """使用本地 CSV 数据作为备选方案"""
    try:
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "../../../docs/tutorials_code/01.begin/600519.csv",
        )
        
        if os.path.exists(csv_path):
            print("使用本地数据文件...")
            df = pd.read_csv(csv_path)
            df["trade_date"] = pd.to_datetime(df["trade_date"].astype(str))
            df = df.set_index("trade_date").sort_index()
            
            # 重命名列
            df = df.rename(columns={"vol": "volume"})
            
            # 确保列顺序正确
            df = df[["open", "high", "low", "close", "volume"]]
            df["openinterest"] = 0
            
            print(f"成功加载本地数据，共 {len(df)} 条记录")
            return df
        else:
            print(f"本地数据文件不存在: {csv_path}")
            return None
            
    except Exception as e:
        print(f"加载本地数据时出错: {e}")
        return None


def run_backtest():
    """运行回测"""
    # 回测参数
    stock_code = "000001.SZ"  # 平安银行
    start_date = "2022-01-01"
    end_date = "2023-12-31"
    initial_cash = 100000.0
    
    print("=" * 50)
    print("简单均线交叉策略回测")
    print("=" * 50)
    print(f"股票代码: {stock_code}")
    print(f"回测期间: {start_date} 至 {end_date}")
    print(f"初始资金: {initial_cash:,.2f}")
    print("-" * 50)
    
    # 获取数据
    dataframe = get_tushare_data(stock_code, start_date, end_date)
    
    # 如果在线数据获取失败，使用本地数据
    if dataframe is None:
        print("在线数据获取失败，使用本地数据...")
        dataframe = get_local_data()
        if dataframe is None:
            print("无法获取数据，程序退出")
            return
    
    # 创建 Cerebro 回测引擎
    cerebro = bt.Cerebro()
    
    # 添加策略
    cerebro.addstrategy(SimpleSmaCrossStrategy)
    
    # 准备数据
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    
    data = bt.feeds.PandasData(
        dataname=dataframe, 
        fromdate=start_dt, 
        todate=end_dt
    )
    
    # 添加数据到引擎
    cerebro.adddata(data)
    
    # 设置初始资金
    cerebro.broker.setcash(initial_cash)
    
    # 设置交易手续费（万分之一）
    cerebro.broker.setcommission(commission=0.0001)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    
    print("开始回测...")
    
    # 运行回测
    results = cerebro.run()
    strategy = results[0]
    
    # 输出回测结果
    final_value = cerebro.broker.getvalue()
    total_return = final_value - initial_cash
    return_rate = (total_return / initial_cash) * 100
    
    print("-" * 50)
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
    
    print("-" * 50)
    
    # 绘制结果
    print("正在生成图表...")
    cerebro.plot(style='candlestick', barup='red', bardown='green')


if __name__ == "__main__":
    run_backtest()
