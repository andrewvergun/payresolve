import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.db import get_connection

MERCHANT_COUNT = 50
TRANSACTION_COUNT = 20_000
PAYOUT_DAYS = 30
DECLINE_CODES = ["insuffiecient_funds", "expired_card", "do_not_honor"]

rng = random.Random(42)
now = datetime.now(timezone.utc)

def build_merchants() -> list[tuple]: 
    countries = ["PL", "DE", "ES", "FR"]
    return [
        (f"m_{i:03}", f"Shop {i:03}", rng.choice(countries))
        for i in range(1, MERCHANT_COUNT + 1)
    ]

def build_transactions(merchant_ids: list[str]) -> list[tuple]: 
    rows = []
    for i in range(1, TRANSACTION_COUNT - 1):
        status = rng.choices(["succeeded", "failed", "refunded"], weights = [88, 10, 2])[0]
        decline_code = rng.choice(DECLINE_CODES) if status == "failed" else None
        created_at = now - timedelta(minutes=rng.randint(1, 30*24*60))
        rows.append((
            f"tx_{i:06}", rng.choice(merchant_ids), f"B-{i}",
            rng.randint(500, 50_000), "EUR", status, decline_code, created_at,
        ))
    paid_at = now - timedelta(hours=3)
    rows.append(("tx_demo_1", "m_001", "A-1043", 24_000, "EUR", "succeeded", None, paid_at))
    rows.append((
        "tx_demo_2", "m_001", "A-1043", 24_000, "EUR", "succeeded", None,
        paid_at + timedelta(seconds=4),
    ))
    return rows

def build_payouts(merchant_ids: list[str]) -> list[tuple]:
    rows = []
    for merchant_id in merchant_ids: 
        for days_ago in range(1, PAYOUT_DAYS + 1):
            created_at = now - timedelta(days = days_ago)
            status = "in_transit" if days_ago <= 2 else "paid"
            rows.append((
                f"po_{merchant_id}_{days_ago:02}", merchant_id,
                rng.randint(50_000, 900_000), "EUR", status,
                created_at, (created_at + timedelta(days=3)).date(),
            ))
    return rows

def main() -> None:
    merchants = build_merchants()
    merchant_ids = [row[0] for row in merchants]

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(Path("sql/schema.sql").read_text(encoding="utf-8"))
        cur.execute("TRUNCATE merchants, transactions, payouts")
        cur.executemany("INSERT INTO merchants VALUES (%s, %s, %s)", merchants)
        cur.executemany(
            "INSERT INTO transactions VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
            build_transactions(merchant_ids),
        )
        cur.executemany(
            "INSERT INTO payouts VALUES (%s, %s, %s, %s, %s, %s, %s)",
            build_payouts(merchant_ids),
        )
    print("Seed completed")


if __name__ == "__main__":
    main()