#!/usr/bin/python
# -*- coding: UTF-8 -*-

# ****************************************************************************
#  Copyright 2022 Charmve. All Rights Reserved.
#  Licensed under the MIT License.
# ****************************************************************************


from datetime import datetime

import backtrader as bt
import pandas as pd

# 导入自定义的数据获取模块
from get_stock_data import get_stock_data_for_boll, get_local_data_for_boll


class BollStrategy(bt.Strategy):  # BOLL策略程序
    params = (
        ("nk", 13),  # 求均值的天数
        ("printlog", False),
    )  # 打印log

    def __init__(self):  # 初始化
        self.data_close = self.datas[0].close  # 指定价格序列
        # 初始化交易指令、买卖价格和手续费
        self.order = None
        self.buy_price = None
        self.buy_comm = None
        # Boll指标计算
        self.top = bt.indicators.BollingerBands(
            self.datas[0], period=self.params.nk
        ).top
        self.bot = bt.indicators.BollingerBands(
            self.datas[0], period=self.params.nk
        ).bot
        # 添加移动均线指标
        self.sma = bt.indicators.SimpleMovingAverage(
            self.datas[0], period=self.params.nk
        )

    def next(self):  # 买卖策略
        if self.order:  # 检查是否有指令等待执行
            return
        # 检查是否持仓
        """
        if not self.position:  # 没有持仓
            if self.data_close[0] > self.sma[0]:  # 执行买入条件判断：收盘价格上涨突破20日均线
                self.order = self.buy(size=100)   # 执行买入
        else:
            if self.data_close[0] < self.sma[0]:  # 执行卖出条件判断：收盘价格跌破20日均线
                self.order = self.sell(size=100)  # 执行卖出
        """
        if not self.position:  # 没有持仓
            if self.data_close[0] < self.bot[0]:  # 收盘价格跌破下轨
                self.log("BUY CREATE, %.2f" % self.data_close[0])
                self.order = self.buy()  # 执行买入
        else:
            if self.data_close[0] > self.top[0]:  # 收盘价格上涨突破上轨
                self.log("SELL CREATE, %.2f" % self.data_close[0])
                self.order = self.sell()  # 执行卖出

    def log(self, txt, dt=None, do_print=False):  # 日志函数
        if self.params.printlog or do_print:
            dt = dt or self.datas[0].datetime.date(0)
            print("%s, %s" % (dt.isoformat(), txt))

    def notify_order(self, order):  # 记录交易执行情况
        # 如果order为submitted/accepted,返回空
        if order.status in [order.Submitted, order.Accepted]:
            return
        # 指令为buy/sell,报告价格结果
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    f"买入:\n价格:{order.executed.price},\
                成本:{order.executed.value},\
                手续费:{order.executed.comm}"
                )
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
            else:
                self.log(
                    f"卖出:\n价格：{order.executed.price},\
                成本: {order.executed.value},\
                手续费{order.executed.comm}"
                )
            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log("交易失败")  # 指令取消/交易失败, 报告结果
        self.order = None

    def notify_trade(self, trade):  # 记录交易收益情况
        if not trade.isclosed:
            return
        self.log(f"策略收益：\n毛收益 {trade.pnl:.2f}, 净收益 {trade.pnlcomm:.2f}")

    def stop(self):  # 回测结束后输出结果
        self.log(
            "(BOLL线： %2d日) 期末总资金 %.2f" % (self.params.nk, self.broker.getvalue()),
            do_print=True,
        )








# 回测参数
code = "600036"  # 股票代码
start_cash = 1000000  # 初始资金为1000000
stake = 100  # 单次交易数量为1手
commfee = 0.0005  # 佣金为万5
sdate = "20210101"  # 回测时间段
edate = "20221206"

if __name__ == "__main__":
    cerebro = bt.Cerebro()  # 创建回测系统实例
    
    # 获取数据
    df_qfq = get_stock_data_for_boll(code, sdate, edate)
    
    # 如果在线数据获取失败，使用本地数据
    if df_qfq is None:
        print("在线数据获取失败，使用本地数据...")
        df_qfq = get_local_data_for_boll()
        if df_qfq is None:
            print("无法获取数据，程序退出")
            exit(1)
    
    # 转换日期格式
    start_date = datetime.strptime(sdate, "%Y%m%d")
    end_date = datetime.strptime(edate, "%Y%m%d")
    
    # 创建数据源
    data = bt.feeds.PandasData(
        dataname=df_qfq, 
        fromdate=start_date, 
        todate=end_date
    )
    
    # 加载数据到回测系统
    cerebro.adddata(data)
    
    # 加载交易策略
    cerebro.addstrategy(BollStrategy, nk=13, printlog=True)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.PyFolio, _name="PyFolio")
    
    # 设置初始资金
    cerebro.broker.setcash(start_cash)
    
    # 设置手续费
    cerebro.broker.setcommission(commission=commfee)
    
    # 设置买入数量
    cerebro.addsizer(bt.sizers.FixedSize, stake=stake)
    
    print("期初总资金: %.2f" % start_cash)
    print("开始回测...")
    
    try:
        # 运行回测
        back = cerebro.run()
        
        # 获取回测结束后的总资金
        end_value = cerebro.broker.getvalue()
        print("期末总资金: %.2f" % end_value)
        
        # 绘制结果
        print("正在生成图表...")
        cerebro.plot()
        
    except Exception as e:
        print(f"回测过程中出错: {e}")
        print("请检查数据格式和策略逻辑")
