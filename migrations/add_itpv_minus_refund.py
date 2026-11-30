"""Add the calculated ITPV-minus-refund column to sales."""

import os
import sys

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from sqlalchemy import create_engine, inspect, text
from backend.fastapi.core.config import get_settings


def get_engine():
    settings = get_settings(os.getenv("ENV_MODE", "dev"))
    database_url = settings.DB_URL or os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("Could not determine database URL")
    return create_engine(database_url)


def run_migration():
    engine = get_engine()
    try:
        if "itpv_minus_refund" in {
            column["name"] for column in inspect(engine).get_columns("sales")
        }:
            print("sales.itpv_minus_refund already exists")
            return True

        with engine.begin() as connection:
            connection.execute(text(
                "ALTER TABLE sales ADD COLUMN itpv_minus_refund "
                "NUMERIC(12, 2) NOT NULL DEFAULT 0.00"
            ))
        print("Added sales.itpv_minus_refund")
        return True
    except Exception as exc:
        print(f"Failed to add sales.itpv_minus_refund: {exc}")
        return False
    finally:
        engine.dispose()


def rollback_migration():
    engine = get_engine()
    try:
        columns = {column["name"] for column in inspect(engine).get_columns("sales")}
        if "itpv_minus_refund" not in columns:
            print("sales.itpv_minus_refund does not exist")
            return True

        with engine.begin() as connection:
            connection.execute(text(
                "ALTER TABLE sales DROP COLUMN itpv_minus_refund"
            ))
        print("Removed sales.itpv_minus_refund")
        return True
    except Exception as exc:
        print(f"Failed to remove sales.itpv_minus_refund: {exc}")
        return False
    finally:
        engine.dispose()


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "upgrade"
    if action not in ("upgrade", "rollback"):
        print("Usage: python migrations/add_itpv_minus_refund.py [upgrade|rollback]")
        sys.exit(2)
    success = run_migration() if action == "upgrade" else rollback_migration()
    sys.exit(0 if success else 1)
