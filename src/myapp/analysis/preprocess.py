"""前処理・集計ロジック

「notebookで試行錯誤して固まった処理」を関数に昇格させた見本。

昇格させるときのコツ:
- DataFrame を受け取り DataFrame を返す純粋関数にする (ファイルI/Oは datasets.py に任せる)
  → pytest で小さな DataFrame を渡すだけでテストできる
- 元の DataFrame を破壊しない (copy してから加工する)
- docstring に「入力に必要な列」を書いておく
"""

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def add_sales_amount(df: pd.DataFrame) -> pd.DataFrame:
    """売上金額列 (amount = quantity x unit_price) を追加する

    Args:
        df: 必要列 = quantity, unit_price

    Returns:
        amount 列が追加された新しい DataFrame
    """
    result = df.copy()
    result["amount"] = result["quantity"] * result["unit_price"]
    logger.debug("amount列を追加しました (%d行)", len(result))
    return result


def monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """商品別・月別の売上サマリーを作る

    Args:
        df: 必要列 = date, item, amount (add_sales_amount 適用後を想定)

    Returns:
        列 = month, item, total_amount, total_quantity
    """
    result = (
        df.assign(month=df["date"].dt.to_period("M").astype(str))
        .groupby(["month", "item"], as_index=False)
        .agg(total_amount=("amount", "sum"), total_quantity=("quantity", "sum"))
    )
    logger.info("月次サマリーを作成: %d行 (%s ~ %s)",
                len(result), result["month"].min(), result["month"].max())
    return result
