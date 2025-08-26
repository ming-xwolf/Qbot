#!/usr/bin/python
# -*- coding: UTF-8 -*-

# ****************************************************************************
#  Description:  收盘价大于简单移动平均价。
#       1、仅制作单股票的日K图，添加网格
#       2、添加网格
#       3、优化x轴和y轴
#       4、给x轴的刻度加上日期标签
#       5、添加均线
#  
#  Copyright 2022 Charmve. All Rights Reserved.
#  Licensed under the MIT License.
# ****************************************************************************


import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('TkAgg')  # 强制使用TkAgg后端
import matplotlib.pyplot as plt
import mplfinance as mpf
from get_stock_data import get_stock_data_for_boll

# 设置matplotlib基本配置
plt.rcParams['axes.unicode_minus'] = False

def paint_dayk(code):
    # 1、获取数据
    try:
        # 尝试使用在线数据源获取数据，使用更近的时间范围
        stock_data = get_stock_data_for_boll(code, "20230101", "20241231")
        if stock_data is None:
            print(f"无法获取 {code} 的在线数据")
            return
    except Exception as e:
        print(f"获取数据失败: {e}")
        return
    
    # 打印数据信息，用于调试
    print(f"数据时间范围: {stock_data.index[0]} 到 {stock_data.index[-1]}")
    print(f"价格范围: 开盘 {stock_data['open'].min():.2f} - {stock_data['open'].max():.2f}")
    print(f"价格范围: 收盘 {stock_data['close'].min():.2f} - {stock_data['close'].max():.2f}")
    
    # 取最近120天的数据
    begin = len(stock_data) - 120
    if begin < 0:
        begin = 0
    
    # 2、准备数据
    plot_data = stock_data[begin:].copy()
    plot_data = plot_data[['open', 'high', 'low', 'close', 'volume']]
    
    # 3、计算移动平均线
    stock_data['Ma5'] = stock_data.close.rolling(window=5).mean()
    stock_data['Ma10'] = stock_data.close.rolling(window=10).mean()
    stock_data['Ma20'] = stock_data.close.rolling(window=20).mean()
    
    # 添加移动平均线到图表数据
    plot_data['Ma5'] = stock_data['Ma5'][begin:]
    plot_data['Ma10'] = stock_data['Ma10'][begin:]
    plot_data['Ma20'] = stock_data['Ma20'][begin:]
    
    # 4、绘制包含均线的K线图
    # 使用英文标签确保兼容性
    title = f'{code} K-Line Chart (with Moving Averages)'
    ylabel = 'Price'
    
    # 绘制图表并尝试显示
    try:
        # 方法1：使用mplfinance的内置显示
        mpf.plot(plot_data, type='candle', style='charles', 
                 title=title, ylabel=ylabel, 
                 volume=True, figsize=(16, 10),
                 addplot=[
                     mpf.make_addplot(plot_data['Ma5'], color='black', width=1.5, label='MA5'),
                     mpf.make_addplot(plot_data['Ma10'], color='orange', width=1.5, label='MA10'),
                     mpf.make_addplot(plot_data['Ma20'], color='purple', width=1.5, label='MA20')
                 ],
                 savefig=dict(fname=f'{code}_kline.jpg', dpi=300, bbox_inches='tight'))
        
        print(f"K线图已保存为 {code}_kline.jpg")
        print("尝试显示图表...")
        
        # 方法2：强制显示
        plt.show(block=True)
        print("图表显示完成")
        
    except Exception as e:
        print(f"显示图表时出错: {e}")
        print("但图片已成功保存，可以直接打开查看")


def main():
    code = '000001'
    paint_dayk(code)


if __name__ == '__main__':
    main()
