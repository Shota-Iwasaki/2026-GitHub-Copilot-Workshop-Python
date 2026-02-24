"""routes.py のユニットテスト"""
import json


class TestIndexRoute:
    """GET / のテスト"""

    def test_index_returns_200(self, client):
        """メインページが200を返すこと"""
        response = client.get("/")
        assert response.status_code == 200

    def test_index_returns_html(self, client):
        """メインページがHTMLを返すこと"""
        response = client.get("/")
        assert b"<!DOCTYPE html>" in response.data

    def test_index_contains_title(self, client):
        """メインページにタイトルが含まれること"""
        response = client.get("/")
        assert "ポモドーロタイマー".encode("utf-8") in response.data

    def test_index_contains_timer_display(self, client):
        """メインページにタイマー表示要素が含まれること"""
        response = client.get("/")
        assert b'id="timer-text"' in response.data

    def test_index_contains_start_button(self, client):
        """メインページに開始ボタンが含まれること"""
        response = client.get("/")
        assert b'id="btn-start"' in response.data

    def test_index_contains_reset_button(self, client):
        """メインページにリセットボタンが含まれること"""
        response = client.get("/")
        assert b'id="btn-reset"' in response.data

    def test_index_contains_mode_tabs(self, client):
        """メインページにモード切替タブが含まれること"""
        response = client.get("/")
        assert b'data-mode="WORK"' in response.data
        assert b'data-mode="SHORT_BREAK"' in response.data
        assert b'data-mode="LONG_BREAK"' in response.data

    def test_index_embeds_settings(self, client):
        """メインページにTestConfigの設定値が埋め込まれていること"""
        response = client.get("/")
        # TestConfig: WORK_DURATION=1
        assert b"work_duration: 1" in response.data


class TestApiSettingsRoute:
    """GET /api/settings のテスト"""

    def test_api_settings_returns_200(self, client):
        """設定APIが200を返すこと"""
        response = client.get("/api/settings")
        assert response.status_code == 200

    def test_api_settings_returns_json(self, client):
        """設定APIがJSONを返すこと"""
        response = client.get("/api/settings")
        assert response.content_type == "application/json"

    def test_api_settings_contains_all_keys(self, client):
        """設定APIのレスポンスに全てのキーが含まれること"""
        response = client.get("/api/settings")
        data = json.loads(response.data)
        assert "work_duration" in data
        assert "short_break" in data
        assert "long_break" in data
        assert "rounds" in data

    def test_api_settings_returns_test_config_values(self, client):
        """設定APIがTestConfigの値を返すこと"""
        response = client.get("/api/settings")
        data = json.loads(response.data)
        assert data["work_duration"] == 1
        assert data["short_break"] == 1
        assert data["long_break"] == 1
        assert data["rounds"] == 2

    def test_api_settings_rejects_post(self, client):
        """設定APIがPOSTを受け付けないこと（405）"""
        response = client.post("/api/settings")
        assert response.status_code == 405


class TestGetSettingsFromConfig:
    """get_settings_from_config() 純粋関数のテスト"""

    def test_returns_correct_dict(self):
        """config辞書から正しい設定辞書が生成されること"""
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from routes import get_settings_from_config

        mock_config = {
            "WORK_DURATION": 30,
            "SHORT_BREAK": 10,
            "LONG_BREAK": 20,
            "ROUNDS": 6,
        }
        result = get_settings_from_config(mock_config)
        assert result == {
            "work_duration": 30,
            "short_break": 10,
            "long_break": 20,
            "rounds": 6,
        }

    def test_returns_dict_type(self):
        """戻り値がdict型であること"""
        from routes import get_settings_from_config

        mock_config = {
            "WORK_DURATION": 25,
            "SHORT_BREAK": 5,
            "LONG_BREAK": 15,
            "ROUNDS": 4,
        }
        result = get_settings_from_config(mock_config)
        assert isinstance(result, dict)

    def test_has_exactly_four_keys(self):
        """戻り値が正確に4つのキーを持つこと"""
        from routes import get_settings_from_config

        mock_config = {
            "WORK_DURATION": 25,
            "SHORT_BREAK": 5,
            "LONG_BREAK": 15,
            "ROUNDS": 4,
        }
        result = get_settings_from_config(mock_config)
        assert len(result) == 4
