"""Populate sales.itpv_minus_refund for existing records."""

import argparse
import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from backend.fastapi.core.config import get_settings


def get_database_url():
    settings = get_settings(os.getenv("ENV_MODE", "dev"))
    database_url = settings.DB_URL or os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("Could not determine database URL")
    return database_url


def backfill(dry_run=False):
    engine = create_engine(get_database_url())
    try:
        with engine.begin() as connection:
            count = connection.execute(
                text("SELECT COUNT(*) FROM sales")
            ).scalar_one()
            print(f"{'Would update' if dry_run else 'Updating'} {count} sales records")
            if dry_run:
                samples = connection.execute(text(
                    "SELECT id, card_itpv, card_refund, "
                    "(card_itpv - card_refund) AS itpv_minus_refund "
                    "FROM sales ORDER BY closure_date LIMIT 10"
                ))
                for row in samples:
                    print(
                        f"{row.id}: {row.card_itpv} - {row.card_refund} "
                        f"= {row.itpv_minus_refund}"
                    )
                return

            connection.execute(text(
                "UPDATE sales SET itpv_minus_refund = card_itpv - card_refund"
            ))
        print("Backfill completed")
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the rows and calculated values without updating records",
    )
    args = parser.parse_args()
    backfill(dry_run=args.dry_run)
