"""order_service のテスト

pytest の基本ルール:
- ファイル名は test_*.py
- 関数名は test_ で始める
- assert 文だけで検証できる(unittest のような assertEqual は不要)

実行方法(venv有効化 & pip install -e ".[dev]" 済みの状態で):
    pytest                          # 全テスト実行
    pytest tests/test_order_service.py          # このファイルだけ
    pytest -k "validate"            # 名前に validate を含むテストだけ
    pytest -m "not slow"            # slow マーカー付きを除外
    pytest --cov=myapp              # カバレッジ付き
"""

import logging

import pytest

from myapp.services.order_service import (
    Order,
    OrderValidationError,
    calculate_total,
    process_order,
    validate_order,
)

# =============================================================================
# 【例1】基本のテスト: 引数にフィクスチャを受け取る
# =============================================================================


def test_calculate_total_basic(sample_order):
    """正常系: 数量 x 単価 が合計になる (sample_order は conftest.py 由来)"""
    assert calculate_total(sample_order) == 300  # 3個 x 100円


# =============================================================================
# 【例2】パラメータ化テスト: 同じロジックを複数の入力値で検証
# =============================================================================
# @pytest.mark.parametrize を使うと、表形式でテストケースを列挙できる。
# 1ケースずつ独立したテストとして実行・レポートされるのが利点。


@pytest.mark.parametrize(
    ("quantity", "unit_price", "expected"),
    [
        (1, 100, 100),        # 最小数量
        (10, 150, 1500),      # 通常ケース
        (999, 1, 999),        # 単価が最小
        (5, 0, 0),            # 無料商品
    ],
)
def test_calculate_total_various(quantity, unit_price, expected):
    order = Order(order_id="P-001", item_name="商品", quantity=quantity, unit_price=unit_price)
    assert calculate_total(order) == expected


# =============================================================================
# 【例3】例外のテスト: pytest.raises で「例外が出ること」を検証
# =============================================================================


def test_validate_order_rejects_zero_quantity():
    """数量0はエラーになる"""
    order = Order(order_id="E-001", item_name="商品", quantity=0, unit_price=100)

    with pytest.raises(OrderValidationError, match="数量は1以上"):
        validate_order(order)


def test_validate_order_rejects_negative_quantity():
    order = Order(order_id="E-002", item_name="商品", quantity=-5, unit_price=100)

    with pytest.raises(OrderValidationError):
        validate_order(order)


# =============================================================================
# 【例4】ログ出力のテスト: caplog (pytest組み込み) でログ内容を検証
# =============================================================================


def test_large_order_emits_warning(caplog):
    """1000個超の注文で WARNING ログが出ることを確認"""
    order = Order(order_id="W-001", item_name="商品", quantity=1500, unit_price=100)

    with caplog.at_level(logging.WARNING):
        validate_order(order)  # 例外にはならず継続できる

    assert "大量注文を検知" in caplog.text
    assert "W-001" in caplog.text


# =============================================================================
# 【例5】統合的なテスト + マーカーの利用
# =============================================================================
# pyproject.toml で登録した slow マーカーを付けておくと、
# 普段は `pytest -m "not slow"` で除外して高速に回せる。


@pytest.mark.slow
def test_process_order_end_to_end(sample_order):
    """検証→計算まで通しで動くこと"""
    assert process_order(sample_order) == 300


def test_process_order_propagates_validation_error():
    """不正注文は例外が呼び出し元まで伝播すること"""
    bad_order = Order(order_id="E-003", item_name="商品", quantity=0, unit_price=100)

    with pytest.raises(OrderValidationError):
        process_order(bad_order)
