from agents.importance_agent import (
    check_email_importance
)
from services.gmail_service import (
    fetch_unread_emails
)


def main():
    emails = fetch_unread_emails(
        max_results=10
    )

    if not emails:
        print("No unread emails found.")
        return

    for email in emails:
        result = check_email_importance(
            email
        )

        print("\n-------------------------")
        print("From:", email["sender_email"])
        print("Subject:", email["subject"])
        print(
            "Important:",
            result["is_important"]
        )
        print(
            "Matched by:",
            result["matched_by"]
        )
        print(
            "Matched value:",
            result["matched_value"]
        )


if __name__ == "__main__":
    main()