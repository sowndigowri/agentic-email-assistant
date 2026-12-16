import base64
import html
import re

from datetime import datetime
from email.message import EmailMessage
from email.utils import parseaddr
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify"
]

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CREDENTIALS_PATH = (
    PROJECT_ROOT / "secrets" / "credentials.json"
)

TOKEN_PATH = (
    PROJECT_ROOT / "secrets" / "token.json"
)


def get_gmail_service():
    credentials = None

    if TOKEN_PATH.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_PATH),
            SCOPES
        )

    if not credentials or not credentials.valid:
        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):
            credentials.refresh(Request())

        else:
            if not CREDENTIALS_PATH.exists():
                raise FileNotFoundError(
                    "credentials.json was not found at: "
                    f"{CREDENTIALS_PATH}"
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH),
                SCOPES
            )

            credentials = flow.run_local_server(
                port=0
            )

        TOKEN_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        TOKEN_PATH.write_text(
            credentials.to_json(),
            encoding="utf-8"
        )

    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


def get_gmail_profile():
    service = get_gmail_service()

    return (
        service.users()
        .getProfile(userId="me")
        .execute()
    )


def get_header(headers, header_name):
    for header in headers:
        if (
            header.get("name", "").lower()
            == header_name.lower()
        ):
            return header.get("value", "")

    return ""


def decode_message_data(encoded_data):
    if not encoded_data:
        return ""

    missing_padding = len(encoded_data) % 4

    if missing_padding:
        encoded_data += "=" * (
            4 - missing_padding
        )

    decoded_bytes = base64.urlsafe_b64decode(
        encoded_data.encode("utf-8")
    )

    return decoded_bytes.decode(
        "utf-8",
        errors="replace"
    )


def clean_html(html_text):
    text = re.sub(
        r"<[^>]+>",
        " ",
        html_text
    )

    text = html.unescape(text)

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip()


def extract_email_body(payload):
    mime_type = payload.get(
        "mimeType",
        ""
    )

    body_data = (
        payload
        .get("body", {})
        .get("data")
    )

    if body_data:
        decoded_body = decode_message_data(
            body_data
        )

        if mime_type == "text/html":
            return clean_html(decoded_body)

        return decoded_body.strip()

    plain_text_body = ""
    html_body = ""

    for part in payload.get("parts", []):
        part_body = extract_email_body(part)
        part_type = part.get("mimeType", "")

        if (
            part_type == "text/plain"
            and part_body
        ):
            plain_text_body = part_body

        elif (
            part_type == "text/html"
            and part_body
        ):
            html_body = part_body

        elif part_body and not plain_text_body:
            plain_text_body = part_body

    return plain_text_body or html_body


def fetch_unread_emails(max_results=10):
    service = get_gmail_service()

    response = (
        service.users()
        .messages()
        .list(
            userId="me",
            q="is:unread",
            maxResults=max_results
        )
        .execute()
    )

    message_items = response.get(
        "messages",
        []
    )

    emails = []

    for message_item in message_items:
        message = (
            service.users()
            .messages()
            .get(
                userId="me",
                id=message_item["id"],
                format="full"
            )
            .execute()
        )

        payload = message.get(
            "payload",
            {}
        )

        headers = payload.get(
            "headers",
            []
        )

        sender_header = get_header(
            headers,
            "From"
        )

        sender_name, sender_email = parseaddr(
            sender_header
        )

        received_at = datetime.fromtimestamp(
            int(
                message.get(
                    "internalDate",
                    0
                )
            ) / 1000
        )

        emails.append({
            "gmail_message_id": message.get("id"),
            "gmail_thread_id": message.get("threadId"),
            "sender_name": sender_name,
            "sender_email": sender_email.lower(),
            "subject": get_header(
                headers,
                "Subject"
            ),
            "snippet": message.get(
                "snippet",
                ""
            ),
            "body": extract_email_body(
                payload
            ),
            "received_at": received_at
        })

    return emails


def send_gmail_reply(
    gmail_message_id,
    gmail_thread_id,
    recipient_email,
    original_subject,
    reply_body
):
    service = get_gmail_service()

    original_message = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=gmail_message_id,
            format="metadata",
            metadataHeaders=[
                "Message-ID",
                "Subject"
            ]
        )
        .execute()
    )

    headers = (
        original_message
        .get("payload", {})
        .get("headers", [])
    )

    original_rfc_message_id = get_header(
        headers,
        "Message-ID"
    )

    subject = (
        original_subject
        or "Email reply"
    )

    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"

    message = EmailMessage()
    message["To"] = recipient_email
    message["Subject"] = subject

    if original_rfc_message_id:
        message["In-Reply-To"] = (
            original_rfc_message_id
        )

        message["References"] = (
            original_rfc_message_id
        )

    message.set_content(reply_body)

    encoded_message = base64.urlsafe_b64encode(
        message.as_bytes()
    ).decode("utf-8")

    request_body = {
        "raw": encoded_message
    }

    if gmail_thread_id:
        request_body["threadId"] = (
            gmail_thread_id
        )

    return (
        service.users()
        .messages()
        .send(
            userId="me",
            body=request_body
        )
        .execute()
    )