class DefaultConfig:
    """デフォルトのアプリケーション設定"""
    WORK_DURATION = 25
    SHORT_BREAK = 5
    LONG_BREAK = 15
    ROUNDS = 4
    TESTING = False


class TestConfig(DefaultConfig):
    """テスト用の設定"""
    TESTING = True
    WORK_DURATION = 1
    SHORT_BREAK = 1
    LONG_BREAK = 1
    ROUNDS = 2
