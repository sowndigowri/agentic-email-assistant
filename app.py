from flask import Flask, jsonify, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from routes.dashboard_routes import dashboard_bp
from routes.whatsapp_webhook import whatsapp_bp
from services.database_service import test_connection


def create_app():
    app = Flask(__name__)

    # Trust the HTTPS protocol and host forwarded by ngrok.
    # This is required for Twilio webhook signature validation.
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_proto=1,
        x_host=1
    )

    app.config.from_object(Config)

    # Register application routes.
    app.register_blueprint(whatsapp_bp)
    app.register_blueprint(dashboard_bp)

    @app.route("/")
    def dashboard():
        return render_template("index.html")

    @app.route("/health")
    def health():
        database_connected = test_connection()

        return jsonify({
            "status": "running",
            "application": "Agentic Email Assistant",
            "database": (
                "connected"
                if database_connected
                else "disconnected"
            )
        })

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=app.config["DEBUG"]
    )