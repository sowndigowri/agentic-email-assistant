from services.email_repository import (
    get_connection
)


def get_dashboard_data():
    connection = get_connection()

    cursor = connection.cursor(
        dictionary=True
    )

    try:
        # Dashboard KPI counts
        cursor.execute(
            """
            SELECT
                COUNT(*) AS important_emails,

                SUM(
                    status = 'PENDING_APPROVAL'
                ) AS pending_approval,

                SUM(
                    status IN ('APPROVED', 'SENT')
                ) AS approved_replies,

                SUM(
                    status = 'REJECTED'
                ) AS rejected_replies,

                SUM(
                    status = 'SENT'
                ) AS sent_replies

            FROM emails
            """
        )

        counts = cursor.fetchone()

        # Get ALL emails.
        # Pagination will be handled by JavaScript.
        cursor.execute(
            """
            SELECT
                id,
                sender_email,
                subject,
                summary,
                draft_reply,
                status,
                received_at
            FROM emails
            ORDER BY id DESC
            """
        )

        all_emails = cursor.fetchall()

        for email in all_emails:
            if email["received_at"]:
                email["received_at"] = (
                    email["received_at"].isoformat()
                )

        return {
            "important_emails": int(
                counts["important_emails"] or 0
            ),

            "pending_approval": int(
                counts["pending_approval"] or 0
            ),

            "approved_replies": int(
                counts["approved_replies"] or 0
            ),

            "rejected_replies": int(
                counts["rejected_replies"] or 0
            ),

            "sent_replies": int(
                counts["sent_replies"] or 0
            ),

            "all_emails": all_emails
        }

    finally:
        cursor.close()
        connection.close()