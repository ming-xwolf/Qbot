#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 BOLL 策略数据格式
验证数据是否正确加载和处理
"""

import pandas as pd
import akshare as ak
from datetime import datetime
import os


def test_akshare_data():
    """测试 AKShare 数据获取"""
    print("=" * 50)
    print("测试 AKShare 数据获取")
    print("=" * 50)
    
    try:
        # 获取招商银行的数据
        code = "600036"
        sdate = "20230101"
        edate = "20231231"
        
        print(f"正在获取 {code} 的历史数据...")
        print(f"时间范围: {sdate} 至 {edate}")
        
        df = ak.stock_zh_a_hist(
            symbol=code, adjust="qfq", start_date=sdate, end_date=edate
        )
        
        if df.empty:
            print("❌ 未获取到数据")
            return None
        
        print(f"✅ 成功获取 {len(df)} 条数据记录")
        print("\n原始数据列名:")
        print(df.columns.tolist())
        print("\n前5行数据:")
        print(df.head())
        print("\n数据类型:")
        print(df.dtypes)
        
        return df
        
    except Exception as e:
        print(f"❌ 获取数据时出错: {e}")
        return None


def test_data_processing(df):
    """测试数据处理"""
    print("\n" + "=" * 50)
    print("测试数据处理")
    print("=" * 50)
    
    try:
        if df is None:
            print("❌ 没有数据可以处理")
            return None
        
        # 只保留前6列
        df_processed = df.iloc[:, :6].copy()
        
        # 重命名列
        df_processed.columns = [
            "date",
            "open",
            "close",
            "high",
            "low",
            "volume",
        ]
        
        print("✅ 列重命名完成")
        print("处理后的列名:", df_processed.columns.tolist())
        
        # 检查数值列
        numeric_columns = ["open", "close", "high", "low", "volume"]
        print(f"\n检查数值列: {numeric_columns}")
        
        for col in numeric_columns:
            print(f"\n{col} 列:")
            print(f"  原始类型: {df_processed[col].dtype}")
            print(f"  前5个值: {df_processed[col].head().tolist()}")
            
            # 尝试转换为数值类型
            try:
                df_processed[col] = pd.to_numeric(df_processed[col], errors='coerce')
                print(f"  转换后类型: {df_processed[col].dtype}")
                print(f"  NaN 数量: {df_processed[col].isna().sum()}")
            except Exception as e:
                print(f"  转换失败: {e}")
        
        # 删除包含 NaN 的行
        original_len = len(df_processed)
        df_processed = df_processed.dropna()
        print(f"\n删除 NaN 行后数据量: {len(df_processed)} (原始: {original_len})")
        
        if df_processed.empty:
            print("❌ 处理后数据为空")
            return None
        
        # 设置日期索引
        df_processed.index = pd.to_datetime(df_processed["date"])
        df_processed = df_processed.sort_index()
        
        # 添加 openinterest 列
        df_processed["openinterest"] = 0
        
        print("\n✅ 数据处理完成")
        print("最终数据信息:")
        print(df_processed.info())
        
        return df_processed
        
    except Exception as e:
        print(f"❌ 数据处理时出错: {e}")
        return None


def test_local_data():
    """测试本地数据"""
    print("\n" + "=" * 50)
    print("测试本地数据")
    print("=" * 50)
    
    try:
        csv_path = os.path.join(
            os.path.dirname(__file__),
            "../../docs/tutorials_code/01.begin/600519.csv",
        )
        
        if not os.path.exists(csv_path):
            print(f"❌ 本地数据文件不存在: {csv_path}")
            return None
        
        print(f"✅ 找到本地数据文件: {csv_path}")
        
        # 读取数据
        df = pd.read_csv(csv_path)
        print(f"✅ 成功读取 {len(df)} 条记录")
        
        print("\n原始数据列名:")
        print(df.columns.tolist())
        
        print("\n前5行数据:")
        print(df.head())
        
        print("\n数据类型:")
        print(df.dtypes)
        
        # 处理数据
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
        
        print(f"\n✅ 本地数据处理完成，最终数据量: {len(df)} 条")
        print("处理后的数据信息:")
        print(df.info())
        
        return df
        
    except Exception as e:
        print(f"❌ 处理本地数据时出错: {e}")
        return None


def main():
    """主函数"""
    print("开始测试 BOLL 策略数据格式...")
    
    # 测试 AKShare 数据
    df_ak = test_akshare_data()
    
    # 测试数据处理
    df_processed = test_data_processing(df_ak)
    
    # 测试本地数据
    df_local = test_local_data()
    
    # 总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    
    if df_processed is not None:
        print("✅ AKShare 数据处理成功")
        print(f"   数据量: {len(df_processed)} 条")
        print(f"   时间范围: {df_processed.index.min()} 至 {df_processed.index.max()}")
    else:
        print("❌ AKShare 数据处理失败")
    
    if df_local is not None:
        print("✅ 本地数据处理成功")
        print(f"   数据量: {len(df_local)} 条")
        print(f"   时间范围: {df_local.index.min()} 至 {df_local.index.max()}")
    else:
        print("❌ 本地数据处理失败")
    
    if df_processed is not None or df_local is not None:
        print("\n🎉 至少有一种数据源可用，可以运行 BOLL 策略了！")
        print("\n下一步:")
        print("1. 运行修复后的 BOLL 策略: python boll_strategy_bt.py")
        print("2. 或者运行其他策略: python simple_sma_cross_demo.py")
    else:
        print("\n❌ 所有数据源都不可用，请检查配置")
    
    print("=" * 50)


if __name__ == "__main__":
    main()
