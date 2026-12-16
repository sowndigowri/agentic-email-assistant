from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client

from config import Config


def validate_twilio_settings():
    required_values = {
        "TWILIO_ACCOUNT_SID":
            Config.TWILIO_ACCOUNT_SID,
        "TWILIO_AUTH_TOKEN":
            Config.TWILIO_AUTH_TOKEN,
        "TWILIO_WHATSAPP_FROM":
            Config.TWILIO_WHATSAPP_FROM,
        "USER_WHATSAPP_TO":
            Config.USER_WHATSAPP_TO
    }

    missing_values = [
        name
        for name, value in required_values.items()
        if not value
    ]

    if missing_values:
        raise ValueError(
            "Missing Twilio settings: "
            + ", ".join(missing_values)
        )


def create_client():
    validate_twilio_settings()

    return Client(
        Config.TWILIO_ACCOUNT_SID,
        Config.TWILIO_AUTH_TOKEN
    )


def send_template_message(client):
    if not Config.TWILIO_CONTENT_SID:
        return {
            "success": False,
            "error_message":
                "TWILIO_CONTENT_SID is missing."
        }

    message = client.messages.create(
        content_sid=Config.TWILIO_CONTENT_SID,
        from_=Config.TWILIO_WHATSAPP_FROM,
        to=Config.USER_WHATSAPP_TO
    )

    return {
        "success": True,
        "message_sid": message.sid,
        "status": message.status,
        "delivery_mode": "TEMPLATE"
    }


def send_whatsapp_message(message_text=None):
    client = create_client()

    if message_text:
        try:
            message = client.messages.create(
                body=message_text,
                from_=Config.TWILIO_WHATSAPP_FROM,
                to=Config.USER_WHATSAPP_TO
            )

            return {
                "success": True,
                "message_sid": message.sid,
                "status": message.status,
                "delivery_mode": "FREE_FORM"
            }

        except TwilioRestException as error:
            if str(error.code) not in {
                "21654",
                "63016"
            }:
                return {
                    "success": False,
                    "error_code": error.code,
                    "error_message": error.msg
                }

    try:
        return send_template_message(client)

    except TwilioRestException as error:
        return {
            "success": False,
            "error_code": error.code,
            "error_message": error.msg
        }