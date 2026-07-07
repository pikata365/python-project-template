"""設定管理モジュール

設計方針:
- 設定値(ログの場所・レベルなど)は環境変数から読み、コードに埋め込まない
- デフォルト値を必ず用意し、環境変数がなくても動くようにする
- 設定の読み取りはこのモジュールに集約する
  → 「この値どこで決まってるの?」と迷ったら必ずここを見ればよい状態を作る

使い方:
    from myapp.config import settings

    print(settings.log_dir)     # Path("logs")
    print(settings.log_level)   # 10 (logging.DEBUG)
"""

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path


def _parse_log_level(name: str) -> int:
    """環境変数の文字列 ("DEBUG" 等) を logging の定数に変換する

    不正な値が来た場合は INFO にフォールバックする(起動を止めない)。

    Note:
        setup_logger 自体も文字列レベルを受け付けるが、そちらは不正値で
        ValueError を投げる仕様(調査用の一時指定なので typo に気づくべき)。
        一方ここの LOG_LEVEL は常設設定なので「不正値でも起動は止めず
        INFO で動かす」方針とし、あえて別々の挙動にしている。
    """
    level = logging.getLevelName(name.upper())
    return level if isinstance(level, int) else logging.INFO


@dataclass(frozen=True)
class Settings:
    """アプリケーション設定(イミュータブル)

    frozen=True にしているため、実行中に設定を書き換えることはできない。
    「いつの間にか設定が変わっていた」系のバグを防ぐ。
    """

    app_env: str = field(
        default_factory=lambda: os.getenv("APP_ENV", "development")
    )
    log_dir: Path = field(
        default_factory=lambda: Path(os.getenv("LOG_DIR", "logs"))
    )
    log_level: int = field(
        default_factory=lambda: _parse_log_level(os.getenv("LOG_LEVEL", "DEBUG"))
    )

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


# モジュール読み込み時に1度だけ生成されるシングルトン的インスタンス
settings = Settings()
