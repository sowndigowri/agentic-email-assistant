import os
import time

import ngrok
from dotenv import load_dotenv


load_dotenv()

auth_token = os.getenv("NGROK_AUTHTOKEN")

if not auth_token:
    raise ValueError(
        "NGROK_AUTHTOKEN is missing from .env"
    )

listener = ngrok.forward(
    5000,
    authtoken=auth_token
)

public_url = listener.url()

print("Ngrok is running.")
print("Public URL:", public_url)
print(
    "WhatsApp webhook:",
    f"{public_url}/webhooks/whatsapp"
)
print("Press Ctrl+C to stop.")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    listener.close()
    print("Ngrok stopped.")