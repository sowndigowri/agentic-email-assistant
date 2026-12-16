from twilio.rest import Client

from config import Config


client = Client(
    Config.TWILIO_ACCOUNT_SID,
    Config.TWILIO_AUTH_TOKEN
)

messages = client.messages.list(limit=10)

for message in messages:
    print("-" * 50)
    print("Message SID:", message.sid)
    print("Direction:", message.direction)
    print("Status:", message.status)
    print(
        "Content SID:",
        getattr(message, "content_sid", None)
    )
    print("Body:", message.body)