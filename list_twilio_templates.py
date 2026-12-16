from twilio.rest import Client

from config import Config


client = Client(
    Config.TWILIO_ACCOUNT_SID,
    Config.TWILIO_AUTH_TOKEN
)

templates = client.content.v1.contents.list(limit=20)

if not templates:
    print("No templates were found.")
else:
    print(f"Found {len(templates)} template(s):\n")

    for template in templates:
        print("Name:", template.friendly_name)
        print("Content SID:", template.sid)
        print("Variables:", template.variables)
        print("Types:", template.types)
        print("-" * 50)