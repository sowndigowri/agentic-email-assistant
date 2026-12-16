from services.twilio_service import (
    send_whatsapp_message
)


def main():
    notification = """
IMPORTANT EMAIL #2

From: invitations@linkedin.com
Subject: I want to connect

Summary:
A LinkedIn user wants to connect with you.

Draft reply:
Thank you for reaching out. I would be glad to connect.

Reply with:
APPROVE 2
or
REJECT 2
""".strip()

    result = send_whatsapp_message(
        notification
    )

    print(result)


if __name__ == "__main__":
    main()