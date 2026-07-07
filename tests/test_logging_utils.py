"""rotating_gzip_logger のテスト

「ファイルを実際に作る系」のテストでは pytest の tmp_path / 自作の
tmp_log_dir フィクスチャを使い、テストごとに隔離された一時ディレクトリで
動かすのがポイント(プロジェクトの logs/ を汚さない・テスト間で干渉しない)。
"""

import gzip
import logging

from myapp.logging_utils import setup_logger


def _cleanup(logger: logging.Logger) -> None:
    """テスト用ロガーのハンドラを閉じて外す

    ロガーはプロセス内でグローバルに共有されるため、
    テスト間の干渉を防ぐには後片付けが必要。
    """
    for h in list(logger.handlers):
        h.close()
        logger.removeHandler(h)


def test_log_file_is_created(tmp_log_dir):
    """setup_logger でログファイルが作成され、書き込まれること"""
    log_file = tmp_log_dir / "test.log"
    logger = setup_logger("test_create", log_file=log_file, console_enabled=False)
    try:
        logger.info("テストメッセージ")

        assert log_file.exists()
        content = log_file.read_text(encoding="utf-8")
        assert "テストメッセージ" in content
        assert "INFO" in content
    finally:
        _cleanup(logger)


def test_same_name_returns_same_logger(tmp_log_dir):
    """同名で2回 setup しても同一インスタンスが返る(二重登録防止)"""
    log_file = tmp_log_dir / "same.log"
    first = setup_logger("test_same", log_file=log_file, console_enabled=False)
    try:
        second = setup_logger("test_same")

        assert first is second
        assert len(first.handlers) == 1  # ハンドラが増殖していないこと
    finally:
        _cleanup(first)


def test_rotation_creates_gzip_files(tmp_log_dir):
    """サイズ超過時に .gz 圧縮されたバックアップが作られること"""
    log_file = tmp_log_dir / "rotate.log"
    logger = setup_logger(
        "test_rotate",
        log_file=log_file,
        max_bytes=2 * 1024,   # 2KB (すぐローテーションさせるため極小に)
        backup_count=3,
        console_enabled=False,
    )
    try:
        for i in range(300):
            logger.debug("ローテーションテスト用メッセージ %04d", i)

        gz_files = sorted(tmp_log_dir.glob("rotate.log.*.gz"))

        # バックアップが作られ、backup_count を超えていないこと
        assert len(gz_files) >= 1
        assert len(gz_files) <= 3

        # 圧縮ファイルが gzip として正しく読めること
        with gzip.open(gz_files[0], "rt", encoding="utf-8") as f:
            first_line = f.readline()
        assert "ローテーションテスト用メッセージ" in first_line
    finally:
        _cleanup(logger)


# =============================================================================
# 以下、ロガー新機能 (v2) のテスト
# =============================================================================


def test_iso8601_timestamp_is_parseable(tmp_log_dir):
    """タイムスタンプがISO 8601形式で、datetime.fromisoformatで直接パースできること"""
    from datetime import datetime

    log_file = tmp_log_dir / "iso.log"
    logger = setup_logger("test_iso", log_file=log_file, console_enabled=False)
    try:
        logger.info("タイムスタンプ確認")

        first_line = log_file.read_text(encoding="utf-8").splitlines()[0]
        token = first_line.split(" ", 1)[0]  # 行頭の1トークン目がタイムスタンプ

        parsed = datetime.fromisoformat(token)  # 失敗すればValueErrorでテストが落ちる
        assert parsed.tzinfo is not None  # タイムゾーン情報が必ず付いていること
    finally:
        _cleanup(logger)


def test_string_log_level_is_accepted(tmp_log_dir):
    """レベルを "WARNING" のような文字列でも指定できること(大文字小文字不問)"""
    log_file = tmp_log_dir / "strlevel.log"
    logger = setup_logger(
        "test_strlevel", log_file=log_file,
        file_level="warning",  # 小文字でもOK
        console_enabled=False,
    )
    try:
        logger.info("これは記録されない")
        logger.warning("これは記録される")

        content = log_file.read_text(encoding="utf-8")
        assert "これは記録されない" not in content
        assert "これは記録される" in content
    finally:
        _cleanup(logger)


def test_invalid_log_level_raises(tmp_log_dir):
    """不明なレベル文字列は ValueError になること(黙って全ログ欠落、を防ぐ仕様)"""
    import pytest

    with pytest.raises(ValueError, match="不明なログレベル"):
        setup_logger("test_badlevel", log_file=tmp_log_dir / "x.log",
                     console_level="VERBOSE")


def test_zero_backup_count_raises(tmp_log_dir):
    """max_bytes>0 かつ backup_count=0 は設定時点で ValueError になること

    (ローテーションが空振りしてログが無限成長する危険な組み合わせのため)
    """
    import pytest

    with pytest.raises(ValueError, match="backup_count"):
        setup_logger("test_badbackup", log_file=tmp_log_dir / "x.log",
                     backup_count=0)


def test_json_format_outputs_one_json_per_line(tmp_log_dir):
    """json_format=True で1行=1JSONになり、例外情報も1行に収まること"""
    import json

    log_file = tmp_log_dir / "json.log"
    logger = setup_logger(
        "test_json", log_file=log_file, json_format=True, console_enabled=False
    )
    try:
        logger.info("JSON形式テスト user=%s", 42)
        try:
            1 / 0
        except ZeroDivisionError:
            logger.exception("例外発生")

        lines = log_file.read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in lines]  # 全行が単体でパース可能

        assert records[0]["level"] == "INFO"
        assert records[0]["message"] == "JSON形式テスト user=42"
        assert "exc_info" in records[1]  # スタックトレースも1行内に格納
        assert "ZeroDivisionError" in records[1]["exc_info"]
    finally:
        _cleanup(logger)


def test_env_var_overrides_console_level(tmp_log_dir, monkeypatch, capsys):
    """env_var指定時、環境変数でコンソールレベルだけが上書きされること

    monkeypatch.setenv はテスト終了後に自動で環境変数を元に戻してくれる。
    capsys は pytest 組み込みで、stdout/stderr への出力を捕捉する。
    """
    monkeypatch.setenv("TEST_LOG_LEVEL", "DEBUG")

    logger = setup_logger(
        "test_envvar",
        file_enabled=False,
        console_level="WARNING",       # 通常はWARNING以上のみのはずだが…
        env_var="TEST_LOG_LEVEL",      # 環境変数がDEBUGなので上書きされる
    )
    try:
        logger.debug("環境変数によりDEBUGが出る")

        captured = capsys.readouterr()
        assert "環境変数によりDEBUGが出る" in captured.err  # コンソール=stderr
    finally:
        _cleanup(logger)


def test_child_logger_inherits_handlers(tmp_log_dir):
    """階層名の子ロガーが親の出力先を継承すること

    main.py で setup_logger("myapp") した後、各モジュールが
    logging.getLogger(__name__) するだけでよい根拠となる挙動。
    """
    log_file = tmp_log_dir / "parent.log"
    parent = setup_logger("test_parent", log_file=log_file, console_enabled=False)
    try:
        child = logging.getLogger("test_parent.child_module")
        child.info("子ロガーからのメッセージ")

        content = log_file.read_text(encoding="utf-8")
        assert "子ロガーからのメッセージ" in content
        assert "test_parent.child_module" in content  # %(name)s で出所が分かる
    finally:
        _cleanup(parent)
