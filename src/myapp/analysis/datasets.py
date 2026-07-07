"""データの入出力 (data/ ディレクトリとのやり取りを集約)

設計方針:
- パスの組み立てはここに集約し、notebook内に "data/raw/..." を直書きしない
  → notebookの置き場所が変わってもパスが壊れない
- data/raw は「手を加えない原本」、data/processed は「加工済み成果物」
- ここでも logging.getLogger(__name__) の定型文だけ。setup_loggerは呼ばない
"""

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

# このファイルの位置から辿ってプロジェクトルートを特定する
# (src/myapp/analysis/datasets.py → 3階層上がルート)
PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"


def make_sample_sales_data(path: Path | None = None, seed: int = 42) -> Path:
    """デモ用の売上データCSVを data/raw に生成する

    実プロジェクトでは、この関数を「DBからの抽出」や
    「APIからのダウンロード」に置き換える。

    Returns:
        生成したCSVのパス
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    path = path or (DATA_RAW / "sales_2026h1.csv")
    path.parent.mkdir(parents=True, exist_ok=True)

    dates = pd.date_range("2026-01-01", "2026-06-30", freq="D")
    items = ["りんご", "みかん", "バナナ"]
    unit_prices = {"りんご": 150, "みかん": 80, "バナナ": 100}

    rows = []
    for date in dates:
        for item in items:
            rows.append(
                {
                    "date": date,
                    "item": item,
                    "quantity": int(rng.integers(1, 50)),
                    "unit_price": unit_prices[item],
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(path, index=False)
    logger.info("サンプルデータを生成しました: %s (%d行)", path, len(df))
    return path


def load_raw_sales(filename: str = "sales_2026h1.csv") -> pd.DataFrame:
    """data/raw から売上CSVを読み込む(型変換込み)

    読み込み時の型指定・パースをここで済ませておくと、
    全notebookで同じ「きれいな状態」からスタートできる。
    """
    path = DATA_RAW / filename
    df = pd.read_csv(path, parse_dates=["date"])
    logger.info("読み込み完了: %s (%d行 x %d列)", path.name, *df.shape)
    return df


def save_processed(df: pd.DataFrame, filename: str) -> Path:
    """加工済みデータを data/processed に保存する"""
    path = DATA_PROCESSED / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("保存完了: %s (%d行)", path, len(df))
    return path
