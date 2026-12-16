from config import Config


def get_sender_domain(sender_email):
    sender_email = sender_email.strip().lower()

    if "@" not in sender_email:
        return ""

    return sender_email.rsplit("@", 1)[1]


def check_email_importance(email_data):
    sender_email = (
        email_data
        .get("sender_email", "")
        .strip()
        .lower()
    )

    sender_domain = get_sender_domain(
        sender_email
    )

    if sender_email in Config.IMPORTANT_SENDERS:
        return {
            "is_important": True,
            "matched_by": "SENDER",
            "matched_value": sender_email
        }

    if sender_domain in Config.IMPORTANT_DOMAINS:
        return {
            "is_important": True,
            "matched_by": "DOMAIN",
            "matched_value": sender_domain
        }

    return {
        "is_important": False,
        "matched_by": None,
        "matched_value": None
    }