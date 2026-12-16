import mysql.connector
from mysql.connector import Error

from config import Config


def get_connection():
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
    )


def test_connection():
    connection = None

    try:
        connection = get_connection()
        return connection.is_connected()

    except Error as error:
        print(f"MySQL connection error: {error}")
        return False

    finally:
        if connection and connection.is_connected():
            connection.close()


def apply_approval_action(
    email_id,
    action,
    whatsapp_message,
    edited_reply=None
):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        connection.start_transaction()

        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, status, draft_reply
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
                "message": f"Email ID {email_id} was not found."
            }

        if email_record["status"] != "PENDING_APPROVAL":
            connection.rollback()

            return {
                "success": False,
                "message": (
                    f"Email ID {email_id} is already in "
                    f"{email_record['status']} status."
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

            response_message = (
                f"Email ID {email_id} was approved."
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

            response_message = (
                f"Email ID {email_id} was rejected."
            )

        elif action == "EDIT":
            cursor.execute(
                """
                UPDATE emails
                SET draft_reply = %s,
                    status = 'PENDING_APPROVAL'
                WHERE id = %s
                """,
                (edited_reply, email_id)
            )

            response_message = (
                f"Draft for email ID {email_id} was updated. "
                "It still requires approval."
            )

        else:
            connection.rollback()

            return {
                "success": False,
                "message": "Unsupported approval action."
            }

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
                whatsapp_message
            )
        )

        connection.commit()

        return {
            "success": True,
            "action": action,
            "email_id": email_id,
            "message": response_message
        }

    except Error as error:
        if connection:
            connection.rollback()

        print(f"Approval database error: {error}")

        return {
            "success": False,
            "message": "The approval could not be saved."
        }

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()