# Python プロジェクト ベストプラクティステンプレート (アプリ + notebook分析 両対応)

venv + src レイアウト + rotating_gzip_logger + pytest + Jupyter notebook を組み合わせた、実際に動作するプロジェクトテンプレートです。**アプリケーション開発とnotebookでのデータ分析を1つのリポジトリで両立**させる構成で、1年後に見返しても迷わないよう例示を豊富に記載しています。

---

## 0. 全体の考え方 (最初に読む)

このテンプレートは次の1つの原則で設計されています。

> **探索は notebook で、確定したコードは `src/` へ昇格させる。**

| | notebook (`notebooks/`) | パッケージ (`src/myapp/`) |
|---|---|---|
| 役割 | 試行錯誤・可視化・レポート | 確定したロジックの置き場 |
| コードの寿命 | 短い(使い捨てでよい) | 長い(育てる) |
| テスト | しない | pytest で必ずする |
| 再利用 | しない | notebook・アプリ双方から import |

notebookに関数定義を溜め込むと「どのnotebookのどのセルにあの処理があったっけ?」となり、1年後に必ず後悔します。**2回以上使う処理は `src/myapp/analysis/` へ移す**、これだけ守れば破綻しません。

---

## 1. ディレクトリ構成と各ファイルの役割

```
myproject/
├── README.md                  ← このファイル。プロジェクトの説明書
├── pyproject.toml             ← 設定の中心 (パッケージ情報・依存グループ・pytest設定)
├── .gitignore                 ← venv / logs / data / .env などコミット禁止物の指定
├── .env.example               ← 必要な環境変数の一覧 (ダミー値でコミットする)
│
├── scripts/
│   └── setup.sh               ← 環境構築の1コマンド化 (notebook有無を引数で選択)
│
├── src/                       ← 「srcレイアウト」: パッケージ本体は必ずこの下
│   └── myapp/                 ← プロジェクトに合わせてリネームする
│       ├── __init__.py
│       ├── __main__.py        ← `python -m myapp` で実行可能にする
│       ├── main.py            ← アプリの入口。setup_logger はここで1回だけ
│       ├── config.py          ← 設定管理。環境変数の読み取りを集約
│       ├── logging_utils/     ← ローテーション+gzip圧縮ロガー
│       ├── services/          ← アプリのビジネスロジック層
│       │   └── order_service.py   ← ロジック+ログ運用の記述見本
│       └── analysis/          ← ★notebookから使う分析コード層
│           ├── datasets.py        ← data/ との入出力を集約 (パス直書き禁止の受け皿)
│           └── preprocess.py      ← notebookから昇格した前処理・集計関数
│
├── notebooks/                 ← ★Jupyter notebook 置き場
│   ├── README.md              ← notebook規約 (命名・5つのルール)
│   └── 20260704_sales_analysis_example.ipynb  ← 規約を実演するサンプル
│
├── data/                      ← ★分析データ (中身はgitignore済み)
│   ├── README.md              ← データの入手方法をここに書き残す運用
│   ├── raw/                   ← 原本。一度置いたら絶対に上書き・編集しない
│   └── processed/             ← 加工済み成果物。raw から再生成できる状態を保つ
│
├── tests/                     ← pytest のテスト (src と対になる構成)
│   ├── conftest.py            ← 共有フィクスチャ
│   ├── test_order_service.py  ← アプリロジックのテスト例
│   ├── test_analysis.py       ← 分析関数のテスト例 (importorskip / monkeypatch)
│   └── test_logging_utils.py  ← ロガーのテスト例
│
└── logs/                      ← 実行時に自動生成 (gitignore済み)
    ├── app.log                ← 現行ログ
    └── app.log.1.gz           ← 過去世代 (圧縮済み)
```

### なぜ「src レイアウト」なのか

1. **テストが「インストールされた状態」の自分のコードを使うことを強制できる。** 直下に置く方式だと、カレントディレクトリのコードが偶然 import できてしまい、「手元では動くが配布すると壊れる」事故が起きやすくなります。
2. **notebookとの相性が良い。** `pip install -e .` さえしておけば、notebooks/ のどこからでも `from myapp.analysis import ...` と書けます。`sys.path.append("..")` のようなハックが不要になります。

### data/ の2層ルール

- **raw**: 入手した原本。読み取り専用として扱い、加工結果で上書きしない
- **processed**: 加工済みの成果物。「raw + コード」からいつでも再生成できる状態を保つ

こうしておくと「元データを壊した」「この中間ファイルどう作ったんだっけ」が起きません。大きなデータや秘匿データはコミットせず、`.gitkeep` でディレクトリ構造だけ共有します。

---

## 2. 環境構築 (venv)

### テンプレートの入手 (ローカルに持ってくる)

PyPI には登録していません。以下のいずれかの方法でローカルに取得してください。
※ URL 中の `pikata365/python-project-template` は、公開したリポジトリの
「ユーザー名/リポジトリ名」に読み替えてください。

```bash
# --- 方法A: tarball をダウンロード (git履歴なし・新プロジェクトの雛形に最適) ---
# git不要。展開されたディレクトリを好きな名前に変えてすぐ使い始められる
curl -L https://github.com/pikata365/python-project-template/archive/refs/heads/main.tar.gz | tar xz
mv python-project-template-main myproject
cd myproject

# --- 方法B: git clone (履歴ごと取得) ---
git clone https://github.com/pikata365/python-project-template.git myproject
cd myproject
rm -rf .git    # 新プロジェクトとして使う場合はテンプレートの履歴を切り離し、
git init       # 自分のリポジトリとして初期化し直す
```

**方法C**: リポジトリの Settings で「Template repository」を有効にしておくと、GitHub上に「Use this template」ボタンが現れます。ボタンから自分の新規リポジトリを作成し、それを `git clone` するのが最も手軽です(履歴の切り離しも不要)。

入手したら「9. このテンプレートを新プロジェクトで使う手順」に沿ってリネームし、以下のセットアップに進みます。

### 初回セットアップ

```bash
# --- 一括でやる場合 ---
bash scripts/setup.sh            # アプリ開発のみ
bash scripts/setup.sh notebook   # アプリ開発 + notebook分析 (通常はこちら)

# --- 手動でやる場合 (中身は同じ) ---
python3 -m venv .venv                 # 1. venv作成
source .venv/bin/activate             # 2. 有効化 (Windows: .venv\Scripts\activate)
pip install --upgrade pip             # 3. pip更新
pip install -e ".[dev,notebook]"      # 4. 本体+開発ツール+notebook環境
python -m ipykernel install --user --name myapp --display-name "Python (myapp)"
                                      # 5. このvenvをJupyterカーネルとして登録
```

### 依存グループの考え方

pyproject.toml で用途別にグループ化しています。**環境の違いは「グループの組み合わせ」でのみ表現**し、野良 `pip install` はしません。

| インストールコマンド | 入るもの | 使う人 |
|---|---|---|
| `pip install -e .` | 本体のみ | 本番実行環境 |
| `pip install -e ".[dev]"` | + pytest | アプリだけ触る人 |
| `pip install -e ".[dev,notebook]"` | + jupyterlab, pandas, matplotlib | 分析もする人 |

### `pip install -e ".[dev,notebook]"` の意味

| 部分 | 意味 |
|---|---|
| `-e` | editable(開発)モード。`src/` の編集が再インストール不要で即反映 |
| `.` | カレントディレクトリの pyproject.toml を読む |
| `[dev,notebook]` | optional-dependencies の dev と notebook グループを両方入れる |

### ライブラリを追加したいとき

**先に pyproject.toml に書いてから** `pip install -e ".[dev,notebook]"` を再実行します。追加先の判断基準:

```toml
dependencies = [ ... ]          # アプリ本体の実行に必要 → ここ
[project.optional-dependencies]
dev = [ ... ]                   # テスト・開発ツール → ここ
notebook = [ ... ]              # 分析でしか使わない (例: scikit-learn, seaborn) → ここ
```

---

## 3. 実行方法

```bash
# アプリの実行
python -m myapp    # 推奨: __main__.py 経由
myapp              # [project.scripts] によりコマンドとしても可

# notebookの起動
jupyter lab        # ブラウザが開いたら notebooks/ 以下で作業
```

---

## 4. ロガーの運用ルール (最重要)

### ルールは2つだけ

```python
# ルール1: setup_logger() は「入口」で1回だけ呼ぶ
#   アプリの入口 = main.py / notebookの入口 = 先頭セル
from myapp.logging_utils import setup_logger
logger = setup_logger("myapp", log_file="logs/app.log")

# ルール2: それ以外の全モジュールでは getLogger(__name__) だけ書く
# (services/xxx.py, analysis/xxx.py 共通)
import logging
logger = logging.getLogger(__name__)
```

### なぜこれで動くのか

Pythonのロガーは名前がドット区切りの階層構造になっています。`setup_logger("myapp", ...)` で親ロガーを設定すると、`myapp.services.order_service` や `myapp.analysis.preprocess` のような子ロガーは**出力先・フォーマットを自動的に継承**します。`%(name)s` によって「どのモジュールが出したログか」も区別できます。

```
2026-07-07T10:00:00.123+09:00 [INFO    ] myapp.analysis.datasets (datasets.py:63) - 読み込み完了: sales_2026h1.csv
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^            ^^^^^^^^^^^^^^^^^^^^^^^ 出所が一目で分かる
タイムスタンプはISO 8601+タイムゾーン付き。行頭トークンを
datetime.fromisoformat() にそのまま渡せる (テスト実例あり)
```

### 場面別の設定例

```python
# アプリ (main.py): ファイル+コンソール、ローテーション+gzip圧縮
setup_logger("myapp", log_file="logs/app.log",
             max_bytes=10 * 1024 * 1024,   # 10MBでローテーション
             backup_count=5,               # 圧縮ログを5世代保持
             file_level="DEBUG",           # レベルは文字列でも int でも指定可
             console_level="INFO",         # コンソールは要点のみ
             env_var="MYAPP_CONSOLE_LOG_LEVEL")  # ↓障害調査の裏口

# notebook: コンソール(セル出力)のみが扱いやすい
setup_logger("myapp", file_enabled=False, console_level="INFO")

# バッチ/cron: コンソールを汚さずファイルのみ。書くまでファイルを作らない
setup_logger("myapp", log_file="logs/batch.log", console_enabled=False, delay=True)

# ログ集約基盤 (jq / pandas / Datadog等) に流す: JSON Lines形式
setup_logger("myapp", log_file="logs/app.log", json_format=True)

# 複数サーバーのログを突き合わせる: タイムスタンプをUTCで統一
setup_logger("myapp", log_file="logs/app.log", utc=True)
```

### 障害調査の裏口 (env_var) — 覚えておくと一番役に立つ機能

`env_var="MYAPP_CONSOLE_LOG_LEVEL"` を指定しておくと(main.py で指定済み)、
**コードを一切変更せず**、起動時の環境変数だけでコンソールをDEBUGモードにできます。

```bash
MYAPP_CONSOLE_LOG_LEVEL=DEBUG python -m myapp   # 調査モードで起動
python -m myapp                                  # 普段どおり (INFO以上)
```

ファイル側のレベルは影響を受けません(常設の記録のため)。

### 注意: 2回目以降の setup_logger は引数が無視される

同名ロガーへの2回目以降の `setup_logger()` 呼び出しは初回設定を維持し、**引数はすべて無視**されます(二重登録防止のための仕様)。「引数を変えたのに反映されない」ときはこれを疑ってください。設定を変えたい場合はプロセスを再起動するか、`logger.handlers.clear()` 後に再setupします。

### レベルの使い分け早見表

| レベル | 用途 | 例 |
|---|---|---|
| DEBUG | 調査用の詳細。ファイルにのみ残す | 変数の中身、計算過程、行数 |
| INFO | 正常系の動作記録 | 読み込み完了、処理件数、保存先 |
| WARNING | 異常だが継続可能 | 欠損値検知、リトライ発生 |
| ERROR | 処理が失敗した | 検証エラー、外部API失敗 |
| CRITICAL | システム停止級 | DB接続不能 |

### よく使うパターン

```python
# 遅延フォーマット: f文字列ではなく %s + 引数 (loggingの慣習)
logger.info("ユーザー %s が %d 件処理", user_id, count)

# 例外はスタックトレース付きで記録 (except節の中で)
try:
    risky_operation()
except SomeError:
    logger.exception("処理に失敗しました")   # ERROR + トレースが自動で付く
    raise
```

過去ログの閲覧は `zcat logs/app.log.1.gz | less` が便利です。

---

## 5. テスト (pytest)

### 実行コマンド集

```bash
pytest                              # 全テスト実行
pytest tests/test_analysis.py       # ファイル指定
pytest -k "monthly"                 # 名前に monthly を含むものだけ
pytest -m "not slow"                # slowマーカー付きを除外して高速に回す
pytest --cov=myapp                  # カバレッジ計測
pytest --cov=myapp --cov-report=html  # HTMLレポート (htmlcov/index.html)
pytest -x                           # 最初の失敗で停止
pytest --lf                         # 前回失敗したテストだけ再実行
```

### 実例カタログ: 知りたいこと → 見る場所

| 知りたいこと | 見るファイル・関数 |
|---|---|
| 基本の書き方 (assert文) | `test_order_service.py` / test_calculate_total_basic |
| 複数の入力値で検証 (parametrize) | 同 / test_calculate_total_various |
| 例外が出ることの検証 (pytest.raises) | 同 / test_validate_order_rejects_zero_quantity |
| ログ出力の検証 (caplog) | 同 / test_large_order_emits_warning |
| 共通の前準備 (フィクスチャ) | `conftest.py` / sample_order |
| 一時ファイル/ディレクトリ (tmp_path) | `test_logging_utils.py` 全般 |
| ロガーのテストと後片付け | 同 / _cleanup 関数 |
| ログのタイムスタンプ形式の検証 | 同 / test_iso8601_timestamp_is_parseable |
| JSON Lines出力の検証 | 同 / test_json_format_outputs_one_json_per_line |
| 環境変数のテスト (monkeypatch.setenv) | 同 / test_env_var_overrides_console_level |
| stderr出力の捕捉 (capsys) | 同 / test_env_var_overrides_console_level |
| 不正設定でValueErrorになることの検証 | 同 / test_invalid_log_level_raises ほか |
| **DataFrameを返す関数のテスト** | `test_analysis.py` / test_add_sales_amount |
| **「入力を破壊しない」ことの検証** | 同 / test_add_sales_amount_does_not_mutate_input |
| **オプション依存があるテストのスキップ (importorskip)** | 同 / ファイル冒頭 |
| **モジュール定数の差し替え (monkeypatch)** | 同 / test_datasets_roundtrip |

### 分析コードのテストの原則

1. **手計算で答えが分かる最小のDataFrame**でテストする (本物のCSVを読まない。データが変わるとテストが壊れるため)
2. 分析関数は「DataFrame in → DataFrame out」の純粋関数にし、ファイルI/Oは `datasets.py` に分離する (`preprocess.py` 冒頭のコメント参照)
3. I/O系のテストは `tmp_path` + `monkeypatch` で実プロジェクトの `data/` から隔離する

---

## 6. notebookとsrcの役割分担 (分析ワークフロー)

### 日常のサイクル

```
1. notebooks/YYYYMMDD_テーマ.ipynb を作る (サンプルを複製すると速い)
2. セルで試行錯誤する
3. 「これは今後も使う」と思った処理を src/myapp/analysis/ の関数に昇格
4. tests/test_analysis.py にテストを足して pytest
5. notebook側は昇格した関数の呼び出しに書き換える (notebookが薄くなる)
```

### 昇格のビフォーアフター例

```python
# --- 昇格前 (notebookのセルに直書きしていた) ---
df["amount"] = df["quantity"] * df["unit_price"]
summary = df.assign(month=df["date"].dt.to_period("M").astype(str)) \
            .groupby(["month", "item"], as_index=False) \
            .agg(total_amount=("amount", "sum"))

# --- 昇格後 (src/myapp/analysis/preprocess.py に移動し、notebookは2行) ---
from myapp.analysis import add_sales_amount, monthly_summary
summary = monthly_summary(add_sales_amount(df))
```

昇格すると: pytestで守られる / 他のnotebookで再利用できる / アプリ側 (`services/`) からも呼べる / gitの差分レビューができる、と良いことずくめです。

### notebookの5つのルール (詳細: notebooks/README.md)

1. ファイル名は `YYYYMMDD_内容.ipynb`
2. 冒頭に「目的・入力・出力」ヘッダを書く
3. 先頭セルで `%autoreload 2` (src編集の即時反映。無いと「直したのに変わらない」で時間を溶かす)
4. `Restart & Run All` で上から通る状態を保つ
5. データパスを直書きせず `myapp.analysis.datasets` の関数を使う

### サンプルnotebookの実例カタログ

`notebooks/20260704_sales_analysis_example.ipynb` に以下がすべて実演されています。

| 知りたいこと | 見るセクション |
|---|---|
| 目的・入力・出力ヘッダの書き方 | 冒頭のMarkdown |
| %autoreload の使い方 | §1 |
| notebookでのロガー設定 (コンソールのみ) | §2 |
| 冪等なデータ準備 (無ければ生成) | §3 |
| 昇格済み関数の利用 | §4, §5 |
| matplotlibでの可視化と日本語フォント注意 | §6 |
| data/processed への成果物保存 | §7 |
| notebookを育てるときの判断基準 | 末尾のMarkdown |

### 日本語をグラフに出したい場合

matplotlib標準フォントは日本語を表示できません(□に化けます)。必要なら pyproject.toml の notebook グループに `"japanize-matplotlib>=1.1"` を追加し、notebookで `import japanize_matplotlib` してください。

---

## 7. 新しいコードを追加する手順 (チートシート)

```bash
# --- アプリ機能を足す場合 ---
touch src/myapp/services/user_service.py   # 冒頭は logger = logging.getLogger(__name__)
touch tests/test_user_service.py
pytest tests/test_user_service.py

# --- 分析を始める場合 ---
cp notebooks/20260704_sales_analysis_example.ipynb notebooks/$(date +%Y%m%d)_new_theme.ipynb
jupyter lab
# 固まった処理は src/myapp/analysis/ へ昇格 → tests/test_analysis.py に追記
```

サブパッケージを切る場合は `__init__.py` を置くのを忘れないこと。

---

## 8. よくあるトラブルと対処

| 症状 | 原因と対処 |
|---|---|
| `ModuleNotFoundError: No module named 'myapp'` | `pip install -e ".[dev,notebook]"` 未実行。venv有効化を確認して再実行 |
| **notebookで myapp が import できない** | Jupyterのカーネルがこのvenvを向いていない。`python -m ipykernel install --user --name myapp` 後、右上のカーネル選択で "Python (myapp)" を選ぶ |
| **srcを直したのにnotebookに反映されない** | 先頭セルの `%autoreload 2` を実行していない。実行済みでも反映されない大改造(クラス定義変更等)はカーネル再起動 |
| **グラフの日本語が□になる** | matplotlib標準フォントの制約。§6末尾の japanize-matplotlib を導入 |
| pytest がテストを見つけない | ファイル名 `test_*.py` / 関数名 `test_*` になっているか確認 |
| pandasが無い環境で test_analysis がSKIPされる | 仕様 (importorskip)。分析テストも回したいなら `".[dev,notebook]"` で入れる |
| ログが二重に出る | setup_logger は入口で1回だけ。モジュール側は getLogger(__name__) のみ |
| setup_loggerの引数を変えたのに反映されない | 同名ロガーの2回目以降は引数無視の仕様(§4参照)。プロセス再起動で解決 |
| `ValueError: backup_count は 1 以上` | 意図的な事故防止。ローテーション不要なら `max_bytes=0` を指定する |
| 本番だけ一時的に詳細ログが見たい | `MYAPP_CONSOLE_LOG_LEVEL=DEBUG` を付けて起動 (§4「障害調査の裏口」) |
| notebookでログがピンク背景に出る | 正常。コンソール出力はstderr行き(stdoutのパイプ処理を汚さない意図的な仕様) |
| venvを作り直したい | `deactivate` → `rm -rf .venv` → `bash scripts/setup.sh notebook` |
| data/processed の中身の作り方が不明 | raw + notebookから再生成できるのが正常状態。生成元notebookのヘッダに出力を明記する規約を守る |

---

## 9. このテンプレートを新プロジェクトで使う手順

1. テンプレートをローカルに取得する (§2「テンプレートの入手」の方法A〜C)
2. `src/myapp/` を新しいパッケージ名にリネーム
3. pyproject.toml の `name` / `[project.scripts]` を新名称に置換
4. コード内の `from myapp.` を一括置換
5. `bash scripts/setup.sh notebook` → `pytest` が全部通れば準備完了
6. `services/order_service.py` と `analysis/` のサンプルを自分のロジックに置き換える
7. サンプルnotebookを複製して最初の分析を始める
