# notebooks/ の規約

詳細な解説はプロジェクトルートの README.md「7. notebookでのデータ分析」を参照。ここでは規約の要点のみ。

## 命名規則

```
YYYYMMDD_内容.ipynb
例: 20260704_sales_analysis_example.ipynb
    20260810_churn_feature_exploration.ipynb
```

日付を先頭に付けると時系列に並び、「いつの分析か」が一目で分かる。

## 5つのルール

1. **冒頭に「目的・入力・出力」のヘッダを書く** (サンプルnotebook参照)
2. **先頭セルで `%autoreload 2` を有効化する** (src編集の即時反映)
3. **`Restart & Run All` で上から通る状態を保つ** (通らないnotebookは腐る)
4. **2回以上使う処理は `src/myapp/analysis/` へ昇格させる** (notebookは薄く)
5. **データパスを直書きしない** (`myapp.analysis.datasets` の関数を使う)

## サンプル

`20260704_sales_analysis_example.ipynb` が上記ルールすべての実演になっている。
新しい分析を始めるときは、これを複製してリネームするのが最速。
