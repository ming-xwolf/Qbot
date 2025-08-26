'''
Author: Charmve yidazhang1@gmail.com
Date: 2023-03-12 18:59:15
LastEditors: Charmve yidazhang1@gmail.com
LastEditTime: 2023-03-12 19:39:28
FilePath: /Qbot/qbot/strategies/rl_strategy_bt.py
Version: 1.0.1
Blogs: charmve.blog.csdn.net
GitHub: https://github.com/Charmve
Description: 在这个强化学习策略示例中，我们使用了Backtrader框架和RLkit库来实现强化学习模型，并将其应用于交易决策中。
在策略初始化时，我们使用BacktraderEnv来创建环境，将其传入强化学习模型中。
在每个交易点，我们使用强化学习模型来预测动作，并根据环境的反馈进行学习。

请注意，这只是一个简单的示例，实际交易需要更多的参数和逻辑处理。在实际交易前，请务必进行充分的测试和评估。

Copyright (c) 2023 by Charmve, All Rights Reserved. 
Licensed under the MIT License.
'''

import backtrader as bt
import backtrader.indicators as btind
import backtrader.feeds as btfeeds
import backtrader.analyzers as btanalyzers
import numpy as np
import pandas as pd

from datetime import date, datetime
from keras.models import Sequential
from keras.layers import Dense, LSTM, Dropout
from sklearn.preprocessing import MinMaxScaler

class RLStrategy(bt.Strategy):
    params = (
        ('period', 10), 
        ('neurons', 50), 
        ('lookback', 20),
        ('maperiod', 15)
    )

    def __init__(self):
        self.dataclose = self.datas[0].close
        self.lookback = self.p.lookback
        
        # 订单跟踪
        self.order = None
        self.buy_order = None
        self.sell_order = None
        
        # 技术指标
        self.sma = btind.SimpleMovingAverage(self.dataclose, period=self.p.maperiod)
        self.rsi = btind.RelativeStrengthIndex(period=14)
        
        # 简单的强化学习模型（简化版）
        self.model = self._build_simple_model() 
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        
        # 状态历史
        self.state_history = []
        self.action_history = []
        
    def _build_simple_model(self):
        """构建简单的神经网络模型"""
        model = Sequential()
        model.add(Dense(32, activation='relu', input_shape=(5,)))
        model.add(Dropout(0.2))
        model.add(Dense(16, activation='relu'))
        model.add(Dense(3, activation='softmax'))  # 买入、卖出、持有
        model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        return model
    
    def _get_state(self):
        """获取当前状态"""
        if len(self.dataclose) < self.lookback:
            return np.zeros(5)
        
        # 计算技术指标作为状态
        price_change = (self.dataclose[0] - self.dataclose[-1]) / self.dataclose[-1]
        sma_ratio = self.dataclose[0] / self.sma[0] if self.sma[0] > 0 else 1.0
        rsi_norm = self.rsi[0] / 100.0 if self.rsi[0] is not None else 0.5
        volume_ratio = self.datas[0].volume[0] / np.mean([self.datas[0].volume[-i] for i in range(1, 6)]) if len(self.datas[0].volume) >= 5 else 1.0
        position_ratio = self.position.size / 100 if self.position else 0.0
        
        state = np.array([price_change, sma_ratio, rsi_norm, volume_ratio, position_ratio])
        return self.scaler.fit_transform(state.reshape(1, -1)).flatten()

    def next(self):
        # 检查是否有待处理的订单
        if self.buy_order or self.sell_order:
            return
            
        # 获取当前状态
        state = self._get_state()
        self.state_history.append(state)
        
        if not self.position:
            # 没有持仓，使用模型预测动作
            try:
                action_probs = self.model.predict(state.reshape(1, -1), verbose=0)[0]
                action = np.argmax(action_probs)
                
                if action == 0:  # 买入
                    self.buy_order = self.buy(size=100)
                    print(f"买入信号: 价格 {self.dataclose[0]:.2f}, 动作概率: {action_probs}")
                elif action == 1:  # 卖出（无持仓时不执行）
                    pass
                # action == 2: 持有
                
            except Exception as e:
                print(f"模型预测失败: {e}")
                # 使用简单的技术指标作为备选
                if (self.rsi[0] < 30 and self.dataclose[0] > self.sma[0]):
                    self.buy_order = self.buy(size=100)
                    print(f"备选买入信号: 价格 {self.dataclose[0]:.2f}")
        else:
            # 有持仓，检查是否应该卖出
            if (self.dataclose[0] > self.position.price * 1.05 or  # 5%止盈
                self.dataclose[0] < self.position.price * 0.95 or  # 5%止损
                self.rsi[0] > 70):  # RSI超买
                self.sell_order = self.sell(size=self.position.size)
                print(f"卖出信号: 价格 {self.dataclose[0]:.2f}, 持仓价格 {self.position.price:.2f}")

    def log(self, txt, dt=None):
        dt = dt or self.datas[0].datetime.date(0)
        print('%s, %s' % (dt.isoformat(), txt))

    def stop(self):
        self.log('(MA Period %2d) Ending Value %.2f' %
                 (self.params.maperiod, self.broker.getvalue()), dt=None)



def get_data(code, start="2020-01-01", end="2023-01-31"):
    """获取股票数据，使用我们的数据模块"""
    try:
        from get_stock_data import get_strategy_data
        # 转换日期格式
        start_str = start.replace("-", "")
        end_str = end.replace("-", "")
        
        df = get_strategy_data(code, start_str, end_str, "akshare")
        if df is None:
            print(f"无法获取 {code} 的数据，使用模拟数据")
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

dataframe = get_data("600018")
start = datetime(2020, 1, 1)
end = datetime(2021, 12, 31)

if __name__ == "__main__":

    # 创建Cerebro引擎
    cerebro = bt.Cerebro()
    cerebro.addstrategy(RLStrategy)

    # 设置数据源
    # data = btfeeds.GenericCSVData(
    #     dataname='mydata.csv',
    #     datetime=0,
    #     high=1,
    #     low=2,
    #     open=3,
    #     close=4,
    #     volume=5,
    #     openinterest=-1,
    # )

    data = bt.feeds.PandasData(dataname=dataframe, fromdate=start, todate=end)
    print(data)

    # 将数据添加到引擎中
    cerebro.adddata(data)

    # 设置初始资金
    cerebro.broker.setcash(10000.0)

    # 设置交易手续费
    cerebro.broker.setcommission(commission=0.001)

    # 添加性能分析器
    cerebro.addanalyzer(btanalyzers.SharpeRatio, _name='mysharpe')

    # 运行引擎
    # cerebro.run()
    thestrats = cerebro.run()

    # 输出性能指标
    thestrat = thestrats[0]
    print('Sharpe Ratio:', thestrat.analyzers.mysharpe.get_analysis()['sharperatio'])
   
    # Plot the result
    cerebro.plot()
