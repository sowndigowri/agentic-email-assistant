from services.gemini_service import analyze_email


def main():
    result = analyze_email(
        sender_name="Test Manager",
        sender_email="manager@example.com",
        subject="Project meeting",
        email_body=(
            "Please attend the project review meeting "
            "tomorrow at 10 AM. Bring the latest project report."
        )
    )

    print("Summary:")
    print(result["summary"])

    print("\nUrgency:")
    print(result["urgency"])

    print("\nDraft reply:")
    print(result["draft_reply"])


if __name__ == "__main__":
    main()