from flask import Blueprint, render_template, jsonify, current_app

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    """メインページを配信する"""
    settings = get_settings_from_config(current_app.config)
    return render_template("index.html", settings=settings)


@bp.route("/api/settings", methods=["GET"])
def api_settings():
    """現在のタイマー設定をJSON形式で返す"""
    settings = get_settings_from_config(current_app.config)
    return jsonify(settings)


def get_settings_from_config(config):
    """Flaskのconfigオブジェクトから設定辞書を生成する（純粋関数）"""
    return {
        "work_duration": config["WORK_DURATION"],
        "short_break": config["SHORT_BREAK"],
        "long_break": config["LONG_BREAK"],
        "rounds": config["ROUNDS"],
    }
