import re

from agents.reply_agent import (
    execute_approved_reply
)
from services.email_repository import (
    get_connection
)


COMMAND_PATTERN = re.compile(
    r"^(APPROVE|REJECT|EDIT)\s+(\d+)"
    r"(?:\s+(.+))?$",
    re.IGNORECASE | re.DOTALL
)


def parse_approval_command(message_text):
    cleaned_message = message_text.strip()

    match = COMMAND_PATTERN.match(
        cleaned_message
    )

    if not match:
        return None

    return {
        "action": match.group(1).upper(),
        "email_id": int(match.group(2)),
        "edited_reply": (
            match.group(3).strip()
            if match.group(3)
            else None
        )
    }


def process_approval_command(message_text):
    command = parse_approval_command(
        message_text
    )

    if not command:
        return {
            "success": False,
            "message": (
                "Invalid command. Use APPROVE 3, "
                "REJECT 3 or EDIT 3 new reply."
            )
        }

    action = command["action"]
    email_id = command["email_id"]
    edited_reply = command["edited_reply"]

    if action == "EDIT" and not edited_reply:
        return {
            "success": False,
            "message": (
                "Enter the new reply after the "
                "email ID."
            )
        }

    connection = get_connection()
    cursor = connection.cursor(
        dictionary=True
    )

    try:
        connection.start_transaction()

        cursor.execute(
            """
            SELECT id, status
            FROM emails
            WHERE id = %s
            FOR UPDATE
            """,
            (email_id,)
        )

        email_record = cursor.fetchone()

        if not email_record:
            connection.rollback()

            return {
                "success": False,
                "message": "Email ID was not found."
            }

        if email_record["status"] != "PENDING_APPROVAL":
            connection.rollback()

            return {
                "success": False,
                "message": (
                    f"Email {email_id} has status "
                    f"{email_record['status']}."
                )
            }

        if action == "APPROVE":
            cursor.execute(
                """
                UPDATE emails
                SET status = 'APPROVED',
                    approved_at = NOW()
                WHERE id = %s
                """,
                (email_id,)
            )

        elif action == "REJECT":
            cursor.execute(
                """
                UPDATE emails
                SET status = 'REJECTED'
                WHERE id = %s
                """,
                (email_id,)
            )

        elif action == "EDIT":
            cursor.execute(
                """
                UPDATE emails
                SET draft_reply = %s
                WHERE id = %s
                """,
                (
                    edited_reply,
                    email_id
                )
            )

        cursor.execute(
            """
            INSERT INTO approval_actions (
                email_id,
                action_type,
                whatsapp_message
            )
            VALUES (%s, %s, %s)
            """,
            (
                email_id,
                action,
                message_text
            )
        )

        connection.commit()

    except Exception as error:
        connection.rollback()

        return {
            "success": False,
            "message": "Database action failed.",
            "error": str(error)
        }

    finally:
        cursor.close()
        connection.close()

    if action == "APPROVE":
        return execute_approved_reply(
            email_id
        )

    if action == "REJECT":
        return {
            "success": True,
            "message": (
                f"Email {email_id} was rejected."
            )
        }

    return {
        "success": True,
        "message": (
            f"Draft for email {email_id} "
            "was updated. Send APPROVE "
            f"{email_id} to send it."
        )
    }