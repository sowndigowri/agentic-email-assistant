from services.twilio_service import send_whatsapp_message


def main():
    try:
        result = send_whatsapp_message()

        if result["success"]:
            print("WhatsApp template submitted successfully.")
            print("Message SID:", result["message_sid"])
            print("Status:", result["status"])
        else:
            print("WhatsApp message failed.")
            print("Error code:", result["error_code"])
            print("Error:", result["error_message"])

    except ValueError as error:
        print("Configuration error:", error)


if __name__ == "__main__":
    main()