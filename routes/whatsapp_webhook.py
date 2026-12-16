from flask import Blueprint, jsonify, request
from twilio.request_validator import RequestValidator

from agents.approval_agent import process_approval_command
from config import Config


whatsapp_bp = Blueprint(
    "whatsapp",
    __name__
)


# ---------------------------------------------------------
# Get the exact external URL used by Twilio
# ---------------------------------------------------------
def get_external_request_url():
    """
    Twilio sends the webhook through HTTPS using ngrok.

    Flask may receive the forwarded request internally as HTTP.
    Twilio signature validation requires the exact HTTPS URL
    that Twilio originally called.
    """

    current_url = request.url

    forwarded_proto = request.headers.get(
        "X-Forwarded-Proto"
    )

    forwarded_host = request.headers.get(
        "X-Forwarded-Host"
    )

    # Use forwarded protocol if ngrok/proxy provides it
    if forwarded_proto:
        forwarded_proto = (
            forwarded_proto
            .split(",")[0]
            .strip()
        )

    # Use forwarded host if available
    if forwarded_host:
        forwarded_host = (
            forwarded_host
            .split(",")[0]
            .strip()
        )

    # -----------------------------------------------------
    # Reconstruct external ngrok URL
    # -----------------------------------------------------
    if forwarded_proto and forwarded_host:

        external_url = (
            f"{forwarded_proto}://"
            f"{forwarded_host}"
            f"{request.path}"
        )

        if request.query_string:
            external_url += (
                "?"
                + request.query_string.decode()
            )

        return external_url

    # -----------------------------------------------------
    # Fallback
    # Flask/ngrok may show HTTP internally even though
    # Twilio called HTTPS.
    # -----------------------------------------------------
    if current_url.startswith("http://"):
        current_url = current_url.replace(
            "http://",
            "https://",
            1
        )

    return current_url


# ---------------------------------------------------------
# Validate Twilio Webhook Signature
# ---------------------------------------------------------
def is_valid_twilio_request():

    signature = request.headers.get(
        "X-Twilio-Signature",
        ""
    )

    # No signature means it is not a valid Twilio request
    if not signature:

        print(
            "No X-Twilio-Signature "
            "header received."
        )

        return False

    # Check Twilio Auth Token
    if not Config.TWILIO_AUTH_TOKEN:

        raise ValueError(
            "TWILIO_AUTH_TOKEN is missing."
        )

    validator = RequestValidator(
        Config.TWILIO_AUTH_TOKEN
    )

    external_url = (
        get_external_request_url()
    )

    # -----------------------------------------------------
    # Debug information
    # Do NOT print the Twilio Auth Token
    # -----------------------------------------------------
    print()
    print(
        "======================================"
    )
    print(
        "TWILIO WEBHOOK VALIDATION"
    )
    print(
        "======================================"
    )

    print(
        "request.url:",
        request.url
    )

    print(
        "request.scheme:",
        request.scheme
    )

    print(
        "Host:",
        request.headers.get(
            "Host"
        )
    )

    print(
        "X-Forwarded-Proto:",
        request.headers.get(
            "X-Forwarded-Proto"
        )
    )

    print(
        "X-Forwarded-Host:",
        request.headers.get(
            "X-Forwarded-Host"
        )
    )

    print(
        "External validation URL:",
        external_url
    )

    print(
        "Signature present:",
        bool(signature)
    )

    print(
        "Twilio Auth Token loaded:",
        bool(
            Config.TWILIO_AUTH_TOKEN
        )
    )

    print(
        "======================================"
    )

    # -----------------------------------------------------
    # Validate signature
    # -----------------------------------------------------
    is_valid = validator.validate(
        external_url,
        request.form,
        signature
    )

    print(
        "Signature valid:",
        is_valid
    )

    print(
        "======================================"
    )
    print()

    return is_valid


# ---------------------------------------------------------
# WhatsApp Webhook
# ---------------------------------------------------------
@whatsapp_bp.route(
    "/webhooks/whatsapp",
    methods=["POST"]
)
def whatsapp_webhook():

    # -----------------------------------------------------
    # Step 1: Validate Twilio signature
    # -----------------------------------------------------
    if not is_valid_twilio_request():

        print(
            "Rejected webhook: "
            "invalid Twilio signature."
        )

        return jsonify({
            "success": False,
            "message":
                "Invalid Twilio signature."
        }), 403

    # -----------------------------------------------------
    # Step 2: Read WhatsApp sender
    # -----------------------------------------------------
    sender = request.form.get(
        "From",
        ""
    ).strip()

    # -----------------------------------------------------
    # Step 3: Read WhatsApp message
    # -----------------------------------------------------
    message_text = request.form.get(
        "Body",
        ""
    ).strip()

    print()
    print(
        "======================================"
    )
    print(
        "WHATSAPP MESSAGE RECEIVED"
    )
    print(
        "======================================"
    )

    print(
        "Sender:",
        sender
    )

    print(
        "Message:",
        message_text
    )

    print(
        "Configured user:",
        Config.USER_WHATSAPP_TO
    )

    print(
        "======================================"
    )

    # -----------------------------------------------------
    # Step 4: Verify authorized user
    # -----------------------------------------------------
    if sender != Config.USER_WHATSAPP_TO:

        print(
            "Rejected webhook: "
            "unauthorized WhatsApp sender."
        )

        return jsonify({
            "success": False,
            "message":
                "Unauthorized sender."
        }), 403

    # -----------------------------------------------------
    # Step 5: Validate message
    # -----------------------------------------------------
    if not message_text:

        return jsonify({
            "success": False,
            "message":
                "Empty WhatsApp message."
        }), 400

    # -----------------------------------------------------
    # Step 6: Process approval command
    # -----------------------------------------------------
    try:

        result = (
            process_approval_command(
                message_text
            )
        )

        print()
        print(
            "Approval result:",
            result
        )

        # -------------------------------------------------
        # Step 7: Return response
        # -------------------------------------------------
        return jsonify(
            result
        ), 200

    except Exception as error:

        print()
        print(
            "Error processing "
            "WhatsApp command:"
        )

        print(
            str(error)
        )

        return jsonify({
            "success": False,
            "message":
                "Error processing "
                "WhatsApp command.",
            "error":
                str(error)
        }), 500