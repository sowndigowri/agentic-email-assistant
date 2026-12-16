import os

from dotenv import load_dotenv


load_dotenv(override=True)


class Config:
    # Flask
    SECRET_KEY = os.getenv(
        "FLASK_SECRET_KEY",
        "development-key"
    )
    DEBUG = (
        os.getenv("FLASK_DEBUG", "False").lower()
        == "true"
    )

    # Gemini
    GEMINI_API_KEY = os.getenv(
        "GEMINI_API_KEY",
        ""
    ).strip()

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.6-flash"
    ).strip()

    # Twilio WhatsApp
    TWILIO_ACCOUNT_SID = os.getenv(
        "TWILIO_ACCOUNT_SID",
        ""
    ).strip()

    TWILIO_AUTH_TOKEN = os.getenv(
        "TWILIO_AUTH_TOKEN",
        ""
    ).strip()

    TWILIO_WHATSAPP_FROM = os.getenv(
        "TWILIO_WHATSAPP_FROM",
        ""
    ).strip()

    USER_WHATSAPP_TO = os.getenv(
        "USER_WHATSAPP_TO",
        ""
    ).strip()

    TWILIO_CONTENT_SID = os.getenv(
        "TWILIO_CONTENT_SID",
        ""
    ).strip()

    # MySQL
    MYSQL_HOST = os.getenv(
        "MYSQL_HOST",
        "localhost"
    )

    MYSQL_PORT = int(
        os.getenv("MYSQL_PORT", "3306")
    )

    MYSQL_USER = os.getenv(
        "MYSQL_USER",
        "root"
    )

    MYSQL_PASSWORD = os.getenv(
        "MYSQL_PASSWORD",
        ""
    )

    MYSQL_DATABASE = os.getenv(
        "MYSQL_DATABASE",
        "email_assistant"
    )

    # Important email filters
    IMPORTANT_SENDERS = {
        value.strip().lower()
        for value in os.getenv(
            "IMPORTANT_SENDERS",
            ""
        ).split(",")
        if value.strip()
    }

    IMPORTANT_DOMAINS = {
        value.strip().lower()
        for value in os.getenv(
            "IMPORTANT_DOMAINS",
            ""
        ).split(",")
        if value.strip()
    }

    # Background monitoring
    CHECK_INTERVAL_SECONDS = int(
        os.getenv(
            "CHECK_INTERVAL_SECONDS",
            "60"
        )
    )