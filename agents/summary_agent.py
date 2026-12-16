from services.gemini_service import analyze_email


def generate_email_analysis(email_data):
    return analyze_email(
        sender_name=email_data.get(
            "sender_name",
            ""
        ),
        sender_email=email_data.get(
            "sender_email",
            ""
        ),
        subject=email_data.get(
            "subject",
            ""
        ),
        email_body=(
            email_data.get("body")
            or email_data.get("snippet", "")
        )
    )