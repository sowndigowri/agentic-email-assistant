import mysql.connector

from config import Config


def get_connection():
    return mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
    )


def find_email_id(gmail_message_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT id
            FROM emails
            WHERE gmail_message_id = %s
            """,
            (gmail_message_id,)
        )

        row = cursor.fetchone()

        return row[0] if row else None

    finally:
        cursor.close()
        connection.close()


def save_pending_email(
    email_data,
    workflow_result
):
    existing_id = find_email_id(
        email_data["gmail_message_id"]
    )

    if existing_id:
        return {
            "created": False,
            "email_id": existing_id
        }

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO emails (
                gmail_message_id,
                gmail_thread_id,
                sender_name,
                sender_email,
                subject,
                email_snippet,
                summary,
                draft_reply,
                status,
                received_at
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
            """,
            (
                email_data["gmail_message_id"],
                email_data["gmail_thread_id"],
                email_data["sender_name"],
                email_data["sender_email"],
                email_data["subject"],
                email_data["snippet"],
                workflow_result["summary"],
                workflow_result["draft_reply"],
                "PENDING_APPROVAL",
                email_data["received_at"]
            )
        )

        connection.commit()

        return {
            "created": True,
            "email_id": cursor.lastrowid
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def mark_email_notified(email_id):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE emails
            SET notified_at = NOW()
            WHERE id = %s
            """,
            (email_id,)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()