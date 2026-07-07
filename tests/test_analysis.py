"""analysis モジュールのテスト

【重要な実例】pytest.importorskip の使い方:
    analysis モジュールは pandas に依存するが、pandas は
    ".[notebook]" グループにしか入っていない。
    ".[dev]" だけの環境 (アプリ開発者) でも pytest 全体が
    落ちないように、pandas が無ければこのファイルのテストを
    まるごと SKIP する。

    → 「オプション依存のコードのテスト」はこのパターンで書く。
"""

import pytest

# pandas が無い環境ではこのファイルの全テストがスキップされる
pd = pytest.importorskip("pandas")

from myapp.analysis.preprocess import add_sales_amount, monthly_summary  # noqa: E402


@pytest.fixture
def sales_df() -> "pd.DataFrame":
    """テスト用の最小データセット

    分析関数のテストは「手計算で答えが分かる最小のデータ」で行うのがコツ。
    本物のCSVを読むと、データが変わるたびテストが壊れる。
    """
    return pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-01-10", "2026-01-20", "2026-02-05"]),
            "item": ["りんご", "りんご", "みかん"],
            "quantity": [2, 3, 10],
            "unit_price": [150, 150, 80],
        }
    )


def test_add_sales_amount(sales_df):
    """amount = quantity x unit_price が正しく計算されること"""
    result = add_sales_amount(sales_df)

    assert result["amount"].tolist() == [300, 450, 800]


def test_add_sales_amount_does_not_mutate_input(sales_df):
    """元の DataFrame を破壊しないこと(copyしてから加工する規約の検証)"""
    add_sales_amount(sales_df)

    assert "amount" not in sales_df.columns


def test_monthly_summary(sales_df):
    """月別・商品別に正しく集計されること"""
    result = monthly_summary(add_sales_amount(sales_df))

    # 2026-01 のりんご: 300 + 450 = 750円 / 2+3 = 5個
    jan_apple = result.query("month == '2026-01' and item == 'りんご'").iloc[0]
    assert jan_apple["total_amount"] == 750
    assert jan_apple["total_quantity"] == 5

    # 2026-02 のみかん: 800円 / 10個
    feb_orange = result.query("month == '2026-02' and item == 'みかん'").iloc[0]
    assert feb_orange["total_amount"] == 800


def test_datasets_roundtrip(tmp_path, monkeypatch):
    """生成→保存→読み込みの一連が成立すること

    【実例】monkeypatch でモジュール定数を差し替え、
    テスト中だけ data/ の場所を一時ディレクトリに向ける。
    実プロジェクトの data/ を汚さずにI/O系をテストする定石。
    """
    from myapp.analysis import datasets

    monkeypatch.setattr(datasets, "DATA_RAW", tmp_path / "raw")
    monkeypatch.setattr(datasets, "DATA_PROCESSED", tmp_path / "processed")

    datasets.make_sample_sales_data()
    df = datasets.load_raw_sales()

    assert len(df) > 0
    assert set(df.columns) == {"date", "item", "quantity", "unit_price"}

    out = datasets.save_processed(df.head(10), "sample_out.csv")
    assert out.exists()
