from services.gmail_service import (
    fetch_unread_emails
)
from workflows.email_workflow import (
    process_email
)


def main():
    emails = fetch_unread_emails(
        max_results=10
    )

    print(
        f"Emails found: {len(emails)}"
    )

    for email in emails:
        print("\n-------------------------")
        print("From:", email["sender_email"])
        print("Subject:", email["subject"])

        result = process_email(email)

        print("Status:", result["status"])

        if result["status"] == "PENDING_APPROVAL":
            print("Summary:", result["summary"])
            print("Urgency:", result["urgency"])
            print(
                "Draft reply:",
                result["draft_reply"]
            )

        elif result["status"] == "FAILED":
            print("Error:", result["error"])


if __name__ == "__main__":
    main()