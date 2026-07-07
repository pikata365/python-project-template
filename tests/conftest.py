"""pytest の共有フィクスチャ定義

conftest.py とは:
    tests/ 直下に置くと、全テストファイルから import なしで
    フィクスチャ(前準備の部品)が使えるようになる特別なファイル。

フィクスチャの使い方:
    テスト関数の引数に「フィクスチャ名」を書くだけで自動注入される。

    def test_something(sample_order):   # ← 引数名で指定
        assert sample_order.quantity == 3
"""

import pytest

from myapp.services.order_service import Order


@pytest.fixture
def sample_order() -> Order:
    """正常系テスト用の標準的な注文データ

    複数のテストで同じ準備コードを書かないための共通部品。
    """
    return Order(order_id="TEST-001", item_name="テスト商品", quantity=3, unit_price=100)


@pytest.fixture
def tmp_log_dir(tmp_path):
    """テスト用の一時ログディレクトリ

    tmp_path は pytest 組み込みのフィクスチャで、
    テストごとに自動生成・自動削除される一時ディレクトリを返す。
    → テストが実プロジェクトの logs/ を汚さない。
    """
    log_dir = tmp_path / "logs"
    log_dir.mkdir()
    return log_dir
