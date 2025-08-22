#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Tushare Pro 接口
验证 token 是否有效，数据获取是否正常
"""

import tushare as ts
import pandas as pd
from datetime import datetime, timedelta


def test_tushare_pro():
    """测试 Tushare Pro 接口"""
    
    # 设置 token
    token = 'f11798770f32be905122f11c537f7e622f187a233d47c815b58d37b7'
    ts.set_token(token)
    
    try:
        # 初始化 Pro 接口
        pro = ts.pro_api()
        print("✓ Tushare Pro 接口初始化成功")
        
        # 测试获取交易日历
        print("\n正在获取交易日历...")
        trade_cal = pro.trade_cal(
            exchange='SSE',
            start_date='20240101',
            end_date='20240131'
        )
        print(f"✓ 成功获取交易日历，共 {len(trade_cal)} 条记录")
        
        # 测试获取股票基本信息
        print("\n正在获取股票基本信息...")
        stock_basic = pro.stock_basic(
            exchange='',
            list_status='L',
            fields='ts_code,symbol,name,area,industry,list_date'
        )
        print(f"✓ 成功获取股票基本信息，共 {len(stock_basic)} 只股票")
        
        # 显示前几只股票
        print("\n前5只股票信息:")
        print(stock_basic.head())
        
        # 测试获取日线数据
        print("\n正在获取平安银行(000001.SZ)的日线数据...")
        end_date = datetime.now().strftime('%Y%m%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y%m%d')
        
        daily_data = pro.daily(
            ts_code='000001.SZ',
            start_date=start_date,
            end_date=end_date
        )
        
        if not daily_data.empty:
            print(f"✓ 成功获取日线数据，共 {len(daily_data)} 条记录")
            print("\n最近5个交易日数据:")
            print(daily_data.head())
            
            # 测试数据格式
            print("\n数据列名:")
            print(daily_data.columns.tolist())
            print("\n数据类型:")
            print(daily_data.dtypes)
            
        else:
            print("✗ 未获取到日线数据")
        
        # 测试获取实时行情
        print("\n正在获取实时行情...")
        try:
            quote = pro.quotes(ts_code='000001.SZ')
            if not quote.empty:
                print("✓ 成功获取实时行情")
                print(quote)
            else:
                print("✗ 未获取到实时行情")
        except Exception as e:
            print(f"获取实时行情时出错: {e}")
        
        print("\n" + "="*50)
        print("✓ Tushare Pro 接口测试完成，接口工作正常！")
        print("="*50)
        
        return True
        
    except Exception as e:
        print(f"✗ Tushare Pro 接口测试失败: {e}")
        return False


def test_data_processing():
    """测试数据处理功能"""
    print("\n正在测试数据处理功能...")
    
    try:
        # 模拟获取的数据
        sample_data = {
            'ts_code': ['000001.SZ', '000001.SZ', '000001.SZ'],
            'trade_date': ['20240101', '20240102', '20240103'],
            'open': [10.0, 10.1, 10.2],
            'high': [10.5, 10.6, 10.7],
            'low': [9.8, 9.9, 10.0],
            'close': [10.2, 10.3, 10.4],
            'vol': [1000000, 1100000, 1200000]
        }
        
        df = pd.DataFrame(sample_data)
        print("✓ 原始数据:")
        print(df)
        
        # 数据处理
        df = df.rename(columns={'vol': 'volume'})
        df['trade_date'] = pd.to_datetime(df['trade_date'])
        df = df.set_index('trade_date').sort_index()
        df = df[['open', 'high', 'low', 'close', 'volume']]
        df['openinterest'] = 0
        
        print("\n✓ 处理后的数据:")
        print(df)
        print("\n✓ 数据类型:")
        print(df.dtypes)
        
        return True
        
    except Exception as e:
        print(f"✗ 数据处理测试失败: {e}")
        return False


if __name__ == "__main__":
    print("开始测试 Tushare Pro 接口...")
    print("="*50)
    
    # 测试接口
    interface_ok = test_tushare_pro()
    
    # 测试数据处理
    data_ok = test_data_processing()
    
    # 总结
    print("\n" + "="*50)
    if interface_ok and data_ok:
        print("🎉 所有测试通过！可以开始使用策略回测了。")
        print("\n使用方法:")
        print("1. 运行简单均线策略: python simple_sma_cross_demo.py")
        print("2. 运行买入持有策略: python simple_buy_hold_demo.py")
    else:
        print("❌ 部分测试失败，请检查配置。")
    print("="*50)
