from src.database import get_connection


def create_ticket(
    username,
    category,
    priority,
    summary,
    idempotency_key,
    simulate_timeout=False
):
    with get_connection() as connection:
        existing = connection.execute(
            "SELECT ticket_id FROM tickets WHERE idempotency_key = ?",
            (idempotency_key,)
        ).fetchone()

        if existing:
            return {
                "success": True,
                "ticket_id": existing["ticket_id"],
                "message": "Existing ticket recovered. No duplicate created."
            }

        count = connection.execute(
            "SELECT COUNT(*) AS total FROM tickets"
        ).fetchone()["total"]

        ticket_id = f"INC-{1043 + count:04d}"

        connection.execute("""
            INSERT INTO tickets (
                ticket_id, idempotency_key, username,
                category, priority, summary
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            ticket_id, idempotency_key, username,
            category, priority, summary
        ))

    # The database transaction is committed before simulating timeout.
    if simulate_timeout:
        raise TimeoutError("Ticket created, but API response timed out.")

    return {
        "success": True,
        "ticket_id": ticket_id,
        "message": "Ticket created successfully."
    }


def create_ticket_safely(
    username, category, priority, summary,
    idempotency_key, simulate_timeout=False
):
    try:
        return create_ticket(
            username, category, priority, summary,
            idempotency_key, simulate_timeout
        )
    except TimeoutError:
        # Retry with the same idempotency key.
        return create_ticket(
            username, category, priority, summary,
            idempotency_key
        )