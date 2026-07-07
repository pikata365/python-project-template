"""データ分析層

notebookから呼び出す「確定済みの分析コード」を置く場所。

運用ルール (README「notebookとsrcの役割分担」参照):
- 試行錯誤は notebook 内で行ってよい
- 2回以上使う関数・固まった前処理は、この analysis/ に関数として昇格させる
  → テストが書ける・他のnotebookやアプリから再利用できる・差分レビューできる
"""
from myapp.analysis.datasets import load_raw_sales, make_sample_sales_data, save_processed
from myapp.analysis.preprocess import add_sales_amount, monthly_summary

__all__ = [
    "make_sample_sales_data",
    "load_raw_sales",
    "save_processed",
    "add_sales_amount",
    "monthly_summary",
]
