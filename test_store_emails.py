from services.email_repository import (
    save_pending_email
)
from services.gmail_service import (
    fetch_unread_emails
)
from workflows.email_workflow import (
    process_email
)


def main():
    emails = fetch_unread_emails(
        max_results=25
    )

    for email in emails:
        result = process_email(email)

        if result["status"] != "PENDING_APPROVAL":
            continue

        saved = save_pending_email(
            email,
            result
        )

        if saved["created"]:
            print(
                "Saved email with ID:",
                saved["email_id"]
            )
        else:
            print(
                "Email already exists with ID:",
                saved["email_id"]
            )


if __name__ == "__main__":
    main()