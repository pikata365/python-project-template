#!/usr/bin/env bash
# =============================================================================
# 開発環境セットアップスクリプト
# 使い方:
#   bash scripts/setup.sh            ... アプリ開発のみ (dev)
#   bash scripts/setup.sh notebook   ... アプリ開発 + notebook分析 (dev,notebook)
# =============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."   # プロジェクトルートへ移動

EXTRAS="dev"
if [[ "${1:-}" == "notebook" ]]; then
    EXTRAS="dev,notebook"
fi

echo "[1/4] venv を作成中..."
python3 -m venv .venv

echo "[2/4] venv を有効化して pip を更新中..."
source .venv/bin/activate
pip install --upgrade pip

echo "[3/4] インストール中: .[${EXTRAS}]"
pip install -e ".[${EXTRAS}]"

if [[ "$EXTRAS" == *notebook* ]]; then
    echo "[4/4] この venv を Jupyter カーネルとして登録中..."
    python -m ipykernel install --user --name myapp --display-name "Python (myapp)"
else
    echo "[4/4] (notebook なしのためカーネル登録はスキップ)"
fi

echo ""
echo "セットアップ完了！次のコマンドで venv を有効化してください:"
echo "  source .venv/bin/activate      (macOS / Linux)"
echo "  .venv\\Scripts\\activate         (Windows)"
echo ""
echo "notebook を使う場合の起動:  jupyter lab"
