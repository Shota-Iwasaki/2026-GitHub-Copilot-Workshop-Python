"""config.py のユニットテスト"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import DefaultConfig, TestConfig


class TestDefaultConfig:
    """DefaultConfig のテスト"""

    def test_work_duration(self):
        """デフォルト作業時間が25分であること"""
        assert DefaultConfig.WORK_DURATION == 25

    def test_short_break(self):
        """デフォルト短い休憩が5分であること"""
        assert DefaultConfig.SHORT_BREAK == 5

    def test_long_break(self):
        """デフォルト長い休憩が15分であること"""
        assert DefaultConfig.LONG_BREAK == 15

    def test_rounds(self):
        """デフォルトラウンド数が4であること"""
        assert DefaultConfig.ROUNDS == 4

    def test_testing_is_false(self):
        """デフォルトではTESTINGがFalseであること"""
        assert DefaultConfig.TESTING is False


class TestTestConfig:
    """TestConfig のテスト"""

    def test_inherits_from_default(self):
        """TestConfigがDefaultConfigを継承していること"""
        assert issubclass(TestConfig, DefaultConfig)

    def test_testing_is_true(self):
        """テスト設定ではTESTINGがTrueであること"""
        assert TestConfig.TESTING is True

    def test_work_duration_is_short(self):
        """テスト用の作業時間が短く設定されていること"""
        assert TestConfig.WORK_DURATION < DefaultConfig.WORK_DURATION

    def test_short_break_is_short(self):
        """テスト用の短い休憩が短く設定されていること"""
        assert TestConfig.SHORT_BREAK <= DefaultConfig.SHORT_BREAK

    def test_long_break_is_short(self):
        """テスト用の長い休憩が短く設定されていること"""
        assert TestConfig.LONG_BREAK <= DefaultConfig.LONG_BREAK


class TestAppFactory:
    """Application Factory のテスト"""

    def test_create_app_returns_flask_app(self):
        """create_app()がFlaskアプリを返すこと"""
        from app import create_app
        from flask import Flask

        app = create_app(TestConfig)
        assert isinstance(app, Flask)

    def test_create_app_with_test_config(self):
        """TestConfigでアプリが生成できること"""
        from app import create_app

        app = create_app(TestConfig)
        assert app.config["TESTING"] is True

    def test_create_app_with_default_config(self):
        """引数なしでDefaultConfigが使用されること"""
        from app import create_app

        app = create_app()
        assert app.config["TESTING"] is False
        assert app.config["WORK_DURATION"] == 25

    def test_create_app_registers_routes(self):
        """create_app()がルートを登録すること"""
        from app import create_app

        app = create_app(TestConfig)
        rules = [rule.rule for rule in app.url_map.iter_rules()]
        assert "/" in rules
        assert "/api/settings" in rules
