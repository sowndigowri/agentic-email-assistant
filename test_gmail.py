from services.gmail_service import get_gmail_profile


def main():
    try:
        profile = get_gmail_profile()

        print("Gmail connected successfully.")
        print("Email:", profile.get("emailAddress"))
        print(
            "Total messages:",
            profile.get("messagesTotal")
        )

    except Exception as error:
        print("Gmail connection failed.")
        print("Error:", error)


if __name__ == "__main__":
    main()