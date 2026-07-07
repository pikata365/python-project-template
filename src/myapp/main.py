"""アプリケーションのエントリーポイント

ロガー設定の重要ルール:
    setup_logger() を呼ぶのは、この main.py の中の【1回だけ】。

仕組み:
    setup_logger("myapp", ...) でルートに近い "myapp" ロガーを設定すると、
    各モジュールが logging.getLogger(__name__) で取得するロガー
    ("myapp.services.order_service" など)は名前の階層構造により
    自動的に "myapp" の設定(出力先・フォーマット)を継承する。

    → 各モジュールに setup_logger を書いて回る必要はない。

実行方法(venv有効化後):
    python -m myapp        # パッケージとして実行
    myapp                  # pyproject.toml の [project.scripts] 経由
"""

import logging

from myapp.config import settings
from myapp.logging_utils import setup_logger
from myapp.services.order_service import Order, OrderValidationError, process_order


def main() -> None:
    # --- ここが唯一の setup_logger 呼び出し場所 ---
    logger = setup_logger(
        "myapp",                                   # パッケージ名と揃える
        log_file=settings.log_dir / "app.log",     # 出力先は config から取得
        max_bytes=10 * 1024 * 1024,                # 10MBでローテーション
        backup_count=5,                            # 圧縮ログを5世代保持
        file_level=settings.log_level,             # ファイルはDEBUGまで全記録
        console_level=logging.INFO,                # コンソールはINFO以上のみ
        env_var="MYAPP_CONSOLE_LOG_LEVEL",         # ↓障害調査用の裏口 (下記参照)
        # json_format=True,                        # ログ集約基盤に送るならJSON Lines化
        # utc=True,                                # 複数サーバーのログ突合にはUTC推奨
    )
    # env_var の効果: コードを一切変更せず、
    #   MYAPP_CONSOLE_LOG_LEVEL=DEBUG python -m myapp
    # と起動するだけでコンソールにDEBUGまで出せる(ファイル側は影響なし)。

    logger.info("アプリケーション開始 (env=%s)", settings.app_env)

    # --- ビジネスロジックの呼び出し例 ---
    orders = [
        Order(order_id="A-001", item_name="りんご", quantity=3, unit_price=150),
        Order(order_id="A-002", item_name="みかん", quantity=1500, unit_price=80),  # WARNING が出る
        Order(order_id="A-003", item_name="バナナ", quantity=0, unit_price=100),    # ERROR になる
    ]

    for order in orders:
        try:
            total = process_order(order)
            logger.info("処理完了: %s → %d円", order.order_id, total)
        except OrderValidationError:
            # process_order 内で logger.exception 済みなので、ここでは継続判断のみ
            logger.info("注文 %s をスキップして続行します", order.order_id)

    logger.info("アプリケーション終了")


if __name__ == "__main__":
    main()
