#!/usr/bin/python
# -*- coding: UTF-8 -*-

# ****************************************************************************
#  Copyright 2022 Charmve. All Rights Reserved.
#  Licensed under the MIT License.
# ****************************************************************************


from datetime import datetime

import akshare as ak
import backtrader as bt
import pandas as pd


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


def get_stock_data(code, start_date, end_date):
    """获取股票数据并进行预处理"""
    try:
        print(f"正在获取 {code} 的历史数据...")
        
        # 利用AKShare获取股票的前复权数据
        df_qfq = ak.stock_zh_a_hist(
            symbol=code, adjust="qfq", start_date=start_date, end_date=end_date
        )
        
        if df_qfq.empty:
            print(f"未获取到数据，请检查股票代码 {code} 和日期范围")
            return None
        
        print(f"成功获取 {len(df_qfq)} 条数据记录")
        
        # 只保留前6列，确保数据完整性
        df_qfq = df_qfq.iloc[:, :6]
        
        # 处理字段命名，以符合Backtrader的要求
        df_qfq.columns = [
            "date",
            "open",
            "close",
            "high",
            "low",
            "volume",
        ]
        
        # 确保所有数值列都是数值类型
        numeric_columns = ["open", "close", "high", "low", "volume"]
        for col in numeric_columns:
            df_qfq[col] = pd.to_numeric(df_qfq[col], errors='coerce')
        
        # 删除包含 NaN 的行
        df_qfq = df_qfq.dropna()
        
        if df_qfq.empty:
            print("数据处理后为空，请检查数据质量")
            return None
        
        # 把date作为日期索引，以符合Backtrader的要求
        df_qfq.index = pd.to_datetime(df_qfq["date"])
        
        # 按日期排序
        df_qfq = df_qfq.sort_index()
        
        # 添加 openinterest 列（Backtrader 需要）
        df_qfq["openinterest"] = 0
        
        print(f"数据处理完成，最终数据量: {len(df_qfq)} 条")
        print("数据列信息:")
        print(df_qfq.info())
        
        return df_qfq
        
    except Exception as e:
        print(f"获取数据时出错: {e}")
        return None


def get_local_data():
    """使用本地 CSV 数据作为备选方案"""
    try:
        import os
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "../docs/tutorials_code/01.begin/600519.csv",
        )
        
        if os.path.exists(csv_path):
            print("使用本地数据文件...")
            df = pd.read_csv(csv_path)
            df["trade_date"] = pd.to_datetime(df["trade_date"].astype(str))
            df = df.set_index("trade_date").sort_index()
            
            # 重命名列
            df = df.rename(columns={"vol": "volume"})
            
            # 确保所有数值列都是数值类型
            numeric_columns = ["open", "high", "low", "close", "volume"]
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # 删除包含 NaN 的行
            df = df.dropna()
            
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
    df_qfq = get_stock_data(code, sdate, edate)
    
    # 如果在线数据获取失败，使用本地数据
    if df_qfq is None:
        print("在线数据获取失败，使用本地数据...")
        df_qfq = get_local_data()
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
