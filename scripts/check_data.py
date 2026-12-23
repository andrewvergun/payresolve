from app.db import get_connection

DUPLICATES_SQL = """
SELECT a.id AS first_id, b.id AS second_id, a.order_id, a.amount_cents,
       EXTRACT(EPOCH FROM b.created_at - a.created_at)::int AS seconds_between
FROM transactions a
JOIN transactions b
  ON  a.merchant_id = b.merchant_id
  AND a.order_id = b.order_id
  AND a.amount_cents = b.amount_cents
  AND a.currency = b.currency
  AND a.created_at < b.created_at
WHERE a.merchant_id = %(merchant_id)s
  AND a.status = 'succeeded'
  AND b.status = 'succeeded'
  AND b.created_at - a.created_at < INTERVAL '5 minutes'
"""

def main() -> None:
    with get_connection() as conn:
        for table in ("merchants", "transactions", "payouts"):
            row = conn.execute(f"SELECT count(*) AS total FROM {table}").fetchone()
            print(f"{table}: {row['total']}")

        duplicates = conn.execute(DUPLICATES_SQL, {"merchant_id": "m_001"}).fetchall()
        print("duplicates:", duplicates)


if __name__ == "__main__":
    main()