from services.email_repository import (
    get_connection
)
from services.gmail_service import (
    send_gmail_reply
)


def update_email_status(email_id, status):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if status == "SENT":
            cursor.execute(
                """
                UPDATE emails
                SET status = 'SENT',
                    replied_at = NOW()
                WHERE id = %s
                """,
                (email_id,)
            )

        else:
            cursor.execute(
                """
                UPDATE emails
                SET status = %s
                WHERE id = %s
                """,
                (
                    status,
                    email_id
                )
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def send_approved_reply(email_id):
    connection = get_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    try:
        cursor.execute(
            """
            SELECT
                id,
                gmail_message_id,
                gmail_thread_id,
                sender_email,
                subject,
                draft_reply,
                status
            FROM emails
            WHERE id = %s
            """,
            (email_id,)
        )

        email_record = cursor.fetchone()

    finally:
        cursor.close()
        connection.close()

    if not email_record:
        return {
            "success": False,
            "message": "Email was not found."
        }

    if email_record["status"] != "APPROVED":
        return {
            "success": False,
            "message": (
                "Email must be approved before "
                "sending."
            )
        }

    try:
        gmail_result = send_gmail_reply(
            gmail_message_id=(
                email_record["gmail_message_id"]
            ),
            gmail_thread_id=(
                email_record["gmail_thread_id"]
            ),
            recipient_email=(
                email_record["sender_email"]
            ),
            original_subject=(
                email_record["subject"]
            ),
            reply_body=(
                email_record["draft_reply"]
            )
        )

        update_email_status(
            email_id,
            "SENT"
        )

        return {
            "success": True,
            "message": "Approved reply sent.",
            "email_id": email_id,
            "gmail_sent_message_id": (
                gmail_result.get("id")
            )
        }

    except Exception as error:
        update_email_status(
            email_id,
            "FAILED"
        )

        return {
            "success": False,
            "message": "Gmail reply failed.",
            "error": str(error)
        }