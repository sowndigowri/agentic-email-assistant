from services.gmail_service import fetch_unread_emails


def main():
    try:
        emails = fetch_unread_emails(
            max_results=5
        )

        print(
            f"Unread emails fetched: {len(emails)}"
        )

        for index, email in enumerate(
            emails,
            start=1
        ):
            print("\n-------------------------")
            print("Email number:", index)
            print("From:", email["sender_email"])
            print("Subject:", email["subject"])
            print("Received:", email["received_at"])
            print(
                "Body:",
                email["body"][:300]
            )

    except Exception as error:
        print("Failed to fetch emails.")
        print("Error:", error)


if __name__ == "__main__":
    main()