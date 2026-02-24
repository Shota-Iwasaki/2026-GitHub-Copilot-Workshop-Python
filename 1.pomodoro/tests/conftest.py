import sys
import os
import pytest

# 1.pomodoro/ をモジュール検索パスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import create_app
from config import TestConfig


@pytest.fixture
def app():
    """テスト用Flaskアプリを生成する"""
    app = create_app(TestConfig)
    yield app


@pytest.fixture
def client(app):
    """テスト用HTTPクライアントを生成する"""
    return app.test_client()
