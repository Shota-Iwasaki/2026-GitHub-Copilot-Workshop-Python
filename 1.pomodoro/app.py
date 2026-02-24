from flask import Flask
from config import DefaultConfig


def create_app(config=None):
    """Application Factoryパターンによるアプリ生成"""
    app = Flask(__name__)
    app.config.from_object(config or DefaultConfig)

    from routes import bp
    app.register_blueprint(bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
