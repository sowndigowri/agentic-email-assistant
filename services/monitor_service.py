from services.email_repository import (
    find_email_id,
    mark_email_notified,
    save_pending_email
)
from services.gmail_service import (
    fetch_unread_emails
)
from services.twilio_service import (
    send_whatsapp_message
)
from workflows.email_workflow import (
    process_email
)


def create_notification(
    email_id,
    email_data,
    workflow_result
):
    return f"""
IMPORTANT EMAIL #{email_id}

From: {email_data["sender_email"]}
Subject: {email_data["subject"]}

Summary:
{workflow_result["summary"]}

Urgency:
{workflow_result["urgency"]}

Draft reply:
{workflow_result["draft_reply"]}

Reply with:
APPROVE {email_id}
REJECT {email_id}
or
EDIT {email_id} your new reply
""".strip()


def monitor_inbox():
    print("Checking Gmail for unread emails...")

    try:
        emails = fetch_unread_emails(
            max_results=25
        )

        for email_data in emails:
            existing_email_id = find_email_id(
                email_data["gmail_message_id"]
            )

            if existing_email_id:
                continue

            workflow_result = process_email(
                email_data
            )

            if (
                workflow_result["status"]
                == "IGNORED"
            ):
                continue

            if (
                workflow_result["status"]
                == "FAILED"
            ):
                print(
                    "Email analysis failed:",
                    workflow_result.get("error")
                )
                continue

            saved_result = save_pending_email(
                email_data,
                workflow_result
            )

            email_id = saved_result["email_id"]

            if not saved_result["created"]:
                continue

            notification_text = create_notification(
                email_id,
                email_data,
                workflow_result
            )

            whatsapp_result = send_whatsapp_message(
                notification_text
            )

            if whatsapp_result["success"]:
                mark_email_notified(email_id)

                print(
                    "Important email stored:",
                    email_id
                )
                print(
                    "WhatsApp delivery mode:",
                    whatsapp_result.get(
                        "delivery_mode"
                    )
                )

            else:
                print(
                    "WhatsApp notification failed:",
                    whatsapp_result
                )

        print("Gmail check completed.")

    except Exception as error:
        print(
            "Inbox monitoring error:",
            error
        )