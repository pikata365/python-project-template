"""注文処理サービス(ビジネスロジックの記述例)

このファイルは「実際のロジックをどう書き、どうログを仕込むか」の見本。
自分のプロジェクトではこのファイルを置き換えて使う。

ロガー運用のポイント:
- 各モジュールの先頭で logging.getLogger(__name__) を呼ぶだけにする
- setup_logger() は main.py で1回だけ呼ぶ(ここでは呼ばない!)
- __name__ は "myapp.services.order_service" になるため、
  親ロガー "myapp" の設定(出力先・レベル)が自動的に継承される
  → 「どのモジュールのログか」が %(name)s で分かる
"""

import logging
from dataclasses import dataclass

# ここがロガー取得の定型文。全モジュール共通でこの1行だけ書く
logger = logging.getLogger(__name__)


@dataclass
class Order:
    """注文データ"""
    order_id: str
    item_name: str
    quantity: int
    unit_price: int  # 円


class OrderValidationError(Exception):
    """注文の検証エラー"""


def calculate_total(order: Order) -> int:
    """注文の合計金額を計算する

    ログの使い分け例:
    - DEBUG: 計算過程などの詳細(ファイルにのみ残る)
    - INFO:  正常完了の記録
    """
    # 遅延フォーマット: f文字列ではなく %s + 引数で渡す(logging の慣習)
    logger.debug("合計金額を計算開始: order_id=%s", order.order_id)

    total = order.quantity * order.unit_price

    logger.info(
        "注文 %s の合計金額: %d円 (%s x %d)",
        order.order_id, total, order.item_name, order.quantity,
    )
    return total


def validate_order(order: Order) -> None:
    """注文内容を検証する。不正なら例外を投げる

    ログの使い分け例:
    - WARNING: 異常だが継続可能な入力
    - ERROR + 例外: 処理を中断すべき状態
    """
    if order.quantity <= 0:
        logger.error(
            "不正な数量です: order_id=%s quantity=%d",
            order.order_id, order.quantity,
        )
        raise OrderValidationError(f"数量は1以上が必要です: {order.quantity}")

    if order.quantity > 1000:
        # 継続はできるが記録しておきたい → WARNING
        logger.warning(
            "大量注文を検知: order_id=%s quantity=%d",
            order.order_id, order.quantity,
        )


def process_order(order: Order) -> int:
    """注文を処理して合計金額を返す(検証→計算のオーケストレーション)

    except節では logger.exception() を使うと
    スタックトレースが自動でログに付く。
    """
    try:
        validate_order(order)
        return calculate_total(order)
    except OrderValidationError:
        logger.exception("注文処理に失敗しました: order_id=%s", order.order_id)
        raise  # 呼び出し元に判断を委ねるため再送出する
