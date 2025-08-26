'''
Author: Charmve yidazhang1@gmail.com
Date: 2023-03-18 18:09:25
LastEditors: Charmve yidazhang1@gmail.com
LastEditTime: 2023-03-18 18:09:26
FilePath: /Qbot/qbot/strategies/get_stack_data.py
Version: 1.0.1
Blogs: charmve.blog.csdn.net
GitHub: https://github.com/Charmve
Description: 

Copyright (c) 2023 by Charmve, All Rights Reserved. 
Licensed under the MIT License.
'''

# 导入必要的库
import pandas as pd

#使用tushare旧版获取数据
import tushare as ts
def get_from_tushare(code,adj='hfq',start='2010-01-01',end='2021-11-05'):
    df=ts.get_k_data(code,autype=adj,start=start,end=end)
    df.index=pd.to_datetime(df.date)
    #原数据已默认按日期进行了排序
    return df
 
#使用tushare pro获取数据
import tushare as ts
token='f11798770f32be905122f11c537f7e622f187a233d47c815b58d37b7'
pro=ts.pro_api(token)
ts.set_token(token)
def get_from_tushare_pro(code,adj='hfq',start='2010-01-01',end='2021-11-05'):
    #code:输入数字字符串，如'300002'
    #start和end输入'年-月-日'需转为'年月日'格式
    if code.startswith('6'):
        code=code+'.SH'
    else:
        code=code+'.SZ'
    start=''.join(start.split('-'))
    end=''.join(end.split('-'))
    df=ts.pro_bar(ts_code=code,adj=adj,start_date=start,end_date=end)
    #原数据是倒序的，所以将时间设置为索引，根据索引重新排序
    df.index=pd.to_datetime(df.trade_date)
    df=df.sort_index()
    return df
 
#使用akshare获取数据,其数据源来自新浪，与tushare旧版本相似
import akshare as ak
def get_from_akshare(code,adj='hfq',start='2010-01-01',end='2021-11-05'):
    if code.startswith('6'):
        code='sh'+code
    else:
        code='sz'+code
    start=''.join(start.split('-'))
    end=''.join(end.split('-'))
    df = ak.stock_zh_a_daily(symbol=code, start_date=start, end_date=end, adjust=adj)
    return df
 
#使用baostock获取数据
import baostock as bs
def get_from_baostock(code,adj='hfq',start='2010-01-01',end='2021-11-05'):
    if code.startswith('6'):
        code='sh.'+code
    else:
        code='sz.'+code
    #转换复权为数字
    if adj=='hfq':
        adj='1'
    elif adj=='qfq':
        adj='2'
    else:
        adj='3'
    #必须登陆和登出系统
    bs.login() #登陆系统
    rs = bs.query_history_k_data_plus(code,
       fields="date,code,open,high,low,close,volume",
       start_date=start, end_date=end,
       frequency="d", adjustflag=adj)
    #adjustflag：复权类型，默认不复权：3；1：后复权；2：前复权
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    #将数据转为dataframe格式
    df = pd.DataFrame(data_list, columns=rs.fields)
    df.index=pd.to_datetime(df.date)
    bs.logout() #登出系统 
    return df

# 通用数据获取函数，支持多种数据源和错误处理
def get_data(code, start="2020-01-01", end="2022-01-31", data_source='tushare', adj='qfq'):
    """
    通用股票数据获取函数
    
    Args:
        code (str): 股票代码，如 '600018'
        start (str): 开始日期，格式 'YYYY-MM-DD'
        end (str): 结束日期，格式 'YYYY-MM-DD'
        data_source (str): 数据源，可选 'tushare', 'tushare_pro', 'akshare', 'baostock'
        adj (str): 复权类型，'qfq'前复权, 'hfq'后复权, 'none'不复权
    
    Returns:
        pd.DataFrame: 包含 OHLCV 数据的 DataFrame
    """
    try:
        if data_source == 'tushare':
            df = get_from_tushare(code, adj, start, end)
        elif data_source == 'tushare_pro':
            df = get_from_tushare_pro(code, adj, start, end)
        elif data_source == 'akshare':
            df = get_from_akshare(code, adj, start, end)
        elif data_source == 'baostock':
            df = get_from_baostock(code, adj, start, end)
        else:
            raise ValueError(f"不支持的数据源: {data_source}")
        
        # 标准化列名和格式
        if 'date' in df.columns:
            df = df.drop('date', axis=1)
        if 'code' in df.columns:
            df = df.drop('code', axis=1)
        
        # 确保包含必要的列
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        if not all(col in df.columns for col in required_columns):
            raise ValueError(f"数据缺少必要的列: {required_columns}")
        
        # 确保数据类型正确
        for col in ['open', 'high', 'low', 'close', 'volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 删除包含 NaN 的行
        df = df.dropna()
        
        # 确保索引是 datetime 类型
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        
        # 添加 openinterest 列（backtrader 需要）
        df["openinterest"] = 0
        
        # 重新排序列
        df = df[["open", "high", "low", "close", "volume", "openinterest"]]
        
        return df
        
    except Exception as e:
        print(f"从 {data_source} 获取数据失败: {e}")
        print("尝试使用备用数据源...")
        
        # 创建示例数据用于测试
        import numpy as np
        dates = pd.date_range(start=start, end=end, freq='D')
        np.random.seed(42)
        base_price = 10.0
        prices = []
        for i in range(len(dates)):
            if i == 0:
                prices.append(base_price)
            else:
                change = np.random.normal(0, 0.02)
                prices.append(prices[-1] * (1 + change))
        
        df = pd.DataFrame({
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices],
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, len(dates)),
            'openinterest': 0
        }, index=dates)
        
        print("已生成模拟数据用于回测")
        return df

# 专门为 BOLL 策略优化的数据获取函数
def get_stock_data_for_boll(code, start_date, end_date):
    """
    获取股票数据并进行预处理，专门为 BOLL 策略优化
    
    Args:
        code (str): 股票代码，如 '600036'
        start_date (str): 开始日期，格式 'YYYYMMDD'
        end_date (str): 结束日期，格式 'YYYYMMDD'
    
    Returns:
        pd.DataFrame: 包含 OHLCV 数据的 DataFrame
    """
    try:
        print(f"正在获取 {code} 的历史数据...")
        
        # 利用AKShare获取股票的前复权数据
        import akshare as ak
        df_qfq = ak.stock_zh_a_hist(
            symbol=code, adjust="qfq", start_date=start_date, end_date=end_date
        )
        
        if df_qfq.empty:
            print(f"未获取到数据，请检查股票代码 {code} 和日期范围")
            return None
        
        print(f"成功获取 {len(df_qfq)} 条数据记录")
        
        # 检查原始数据的列名
        print(f"原始数据列名: {df_qfq.columns.tolist()}")
        
        # 根据实际的列名来重命名，而不是假设顺序
        column_mapping = {}
        for col in df_qfq.columns:
            if '日期' in col or 'date' in col.lower():
                column_mapping[col] = 'date'
            elif '开盘' in col or 'open' in col.lower():
                column_mapping[col] = 'open'
            elif '收盘' in col or 'close' in col.lower():
                column_mapping[col] = 'close'
            elif '最高' in col or 'high' in col.lower():
                column_mapping[col] = 'high'
            elif '最低' in col or 'low' in col.lower():
                column_mapping[col] = 'low'
            elif '成交量' in col or 'volume' in col.lower():
                column_mapping[col] = 'volume'
        
        # 重命名列
        df_qfq = df_qfq.rename(columns=column_mapping)
        
        # 确保包含必要的列
        required_columns = ['date', 'open', 'close', 'high', 'low', 'volume']
        if not all(col in df_qfq.columns for col in required_columns):
            print(f"缺少必要的列: {[col for col in required_columns if col not in df_qfq.columns]}")
            return None
        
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

def get_local_data_for_boll():
    """使用本地 CSV 数据作为备选方案，专门为 BOLL 策略优化"""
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

def get_strategy_data(code, start_date="20200101", end_date="20231231", data_source='akshare', **kwargs):
    """
    专门为策略文件设计的数据获取函数
    
    Args:
        code (str): 股票代码，如 '600018'
        start_date (str): 开始日期，格式 'YYYYMMDD'
        end_date (str): 结束日期，格式 'YYYYMMDD'
        data_source (str): 数据源，可选 'akshare', 'tushare_pro', 'baostock'
        **kwargs: 其他参数
    
    Returns:
        pd.DataFrame: 标准化的股票数据，符合 Backtrader 要求
    """
    try:
        if data_source == 'akshare':
            return get_stock_data_for_boll(code, start_date, end_date)
        elif data_source == 'tushare_pro':
            # 转换日期格式
            start_str = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:8]}"
            end_str = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:8]}"
            return get_from_tushare_pro(code, start=start_str, end=end_str)
        elif data_source == 'baostock':
            # 转换日期格式
            start_str = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:8]}"
            end_str = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:8]}"
            return get_from_baostock(code, start=start_str, end=end_str)
        else:
            print(f"不支持的数据源: {data_source}，使用 akshare 作为默认")
            return get_stock_data_for_boll(code, start_date, end_date)
            
    except Exception as e:
        print(f"获取策略数据失败: {e}，使用模拟数据")
        # 生成模拟数据作为备选
        import numpy as np
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        df = pd.DataFrame({
            'open': np.random.uniform(10, 20, len(dates)),
            'high': np.random.uniform(20, 25, len(dates)),
            'low': np.random.uniform(5, 15, len(dates)),
            'close': np.random.uniform(10, 20, len(dates)),
            'volume': np.random.uniform(1000000, 5000000, len(dates)),
            'openinterest': 0
        }, index=dates)
        return df

def create_strategy_template(strategy_name, description="", author="", date=""):
    """
    创建策略文件模板
    
    Args:
        strategy_name (str): 策略名称
        description (str): 策略描述
        author (str): 作者名
        date (str): 创建日期
    
    Returns:
        str: 策略文件模板内容
    """
    template = f'''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
策略名称: {description or strategy_name}
作者: {author or "Qbot Team"}
创建时间: {date or "2024"}
"""

import backtrader as bt
import pandas as pd
import numpy as np
from datetime import datetime
from get_stock_data import get_strategy_data

class {strategy_name}(bt.Strategy):
    """
    {description or strategy_name} 策略
    """
    params = (
        ('param1', 10),      # 参数1
        ('param2', 20),      # 参数2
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
        self.sma = bt.indicators.SimpleMovingAverage(self.dataclose, period=self.p.param1)
        
        # 其他初始化代码...
    
    def next(self):
        """主要策略逻辑"""
        # 检查是否有待处理的订单
        if self.buy_order or self.sell_order:
            return
        
        # 策略逻辑
        if not self.position:  # 没有持仓
            if self.should_buy():
                self.buy_order = self.buy(size=100)
                print(f"买入信号: 价格 {{self.dataclose[0]:.2f}}")
        else:  # 有持仓
            if self.should_sell():
                self.sell_order = self.sell(size=self.position.size)
                print(f"卖出信号: 价格 {{self.dataclose[0]:.2f}}")
    
    def should_buy(self):
        """买入条件判断"""
        # 实现买入逻辑
        return False
    
    def should_sell(self):
        """卖出条件判断"""
        # 实现卖出逻辑
        return False

if __name__ == "__main__":
    # 获取数据
    dataframe = get_strategy_data("600018", "20200101", "20231231")
    
    # 创建 Cerebro 引擎
    cerebro = bt.Cerebro()
    cerebro.addstrategy({strategy_name})
    
    # 添加数据
    data = bt.feeds.PandasData(dataname=dataframe)
    cerebro.adddata(data)
    
    # 设置初始资金和手续费
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001)
    
    # 添加分析器
    cerebro.addanalyzer(btanalyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(btanalyzers.Returns, _name='returns')
    
    # 运行回测
    results = cerebro.run()
    strat = results[0]
    
    # 输出结果
    print(f"夏普比率: {{strat.analyzers.sharpe.get_analysis()['sharperatio']:.4f}}")
    print(f"总收益率: {{strat.analyzers.returns.get_analysis()['rtot']:.4f}}")
    
    # 绘制结果
    cerebro.plot()
'''
    return template