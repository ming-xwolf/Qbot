import os
import pandas as pd

from backtest_base import BacktestStrategyTemplate


class SimpleBuyHoldStrategy(BacktestStrategyTemplate):
    name = "SimpleBuyHoldStrategy"

    def get_singal(self, bars: pd.DataFrame):
        # 第一天开仓买入，此后保持原有仓位
        if len(self.signals) == 0:
            return 1
        return -1

    def get_scores(self, df: pd.DataFrame):
        # 为了便于可视化，直接使用收盘价作为“分数”曲线
        return df.close


def load_sample_bars():
    # 使用仓库内置示例数据，避免外部数据源依赖
    csv_path = os.path.join(
        os.path.dirname(__file__),
        "../../../docs/tutorials_code/01.begin/600519.csv",
    )
    df = pd.read_csv(csv_path)
    df["trade_date"] = pd.to_datetime(df["trade_date"].astype(str))
    df = df.set_index("trade_date").sort_index()

    # 仅保留策略所需列，并做统一命名
    bars = df[["open", "high", "low", "close", "vol"]].rename(
        columns={"vol": "volume"}
    )
    stock_code = df["ts_code"].iloc[0] if "ts_code" in df.columns else "SAMPLE"
    return stock_code, bars


if __name__ == "__main__":
    stock_code, bars = load_sample_bars()
    days = min(250, len(bars))

    strategy = SimpleBuyHoldStrategy(stock_code, bars, days=days)
    strategy.process()
    strategy.show_plt()


