# Database Migrations

## Available Migrations

### 1. add_review_fields
Adds `review_state` and `review_observations` fields to expense, payroll, and sales tables.
- Default review_state: 'pending'
- Supports review states: pending, approved, rejected

### 2. add_soft_delete
Adds `deleted_at` timestamp fields to users and branches tables for soft delete support.
- Prevents data loss from user/branch deletions
- Preserves historical records for payroll, sales, and expenses
- Creates indexes on deleted_at for query performance

### 3. add_branch_timestamps
Adds `created_at` and `updated_at` timestamp fields to branches table.
- Required for Branch model compatibility
- Includes automatic trigger to update updated_at on record changes
- Run this if you get "column branches.created_at does not exist" errors

### 4. add_audit_fields
Adds `create_user`, `last_updated_at` and `last_updated_user` audit columns to sales, expenses, payroll, and time_entries tables.
- User columns store role-qualified usernames such as `superadmin:carol`, `admin:alice` or `user:bob`
- All columns are nullable; existing rows are left `NULL` because the original actor is unknown
- Also adds `create_user` only (not exposed in API responses) to branches, users, and admins; records created by the startup seed or bootstrap endpoint are stamped `system`
- Rollback: `PYTHONPATH=. python migrations/add_audit_fields.py rollback`

### 5. add_itpv_minus_refund
Adds the calculated `itpv_minus_refund` column to sales (`card_itpv - card_refund`).
- Run `python run_migration.py add_itpv_minus_refund` to add the column.
- Run `python scripts/backfill_itpv_minus_refund.py` to populate existing sales records.
- Use `python scripts/backfill_itpv_minus_refund.py --dry-run` to preview the backfill.

## Running Migrations in Production (Railway)

### Option 1: Using Migration Runner (Recommended)
```bash
# Connect to Railway
railway ssh

# Run specific migration using the runner script
python run_migration.py add_review_fields
python run_migration.py add_soft_delete
python run_migration.py add_branch_timestamps
python run_migration.py add_audit_fields
python run_migration.py add_itpv_minus_refund
python scripts/backfill_itpv_minus_refund.py
```

### Option 2: Manual Migration
```bash
# Connect to Railway
railway ssh

# Set Python path and run migration
PYTHONPATH=/app python migrations/add_review_fields.py
PYTHONPATH=/app python migrations/add_soft_delete.py
PYTHONPATH=/app python migrations/add_branch_timestamps.py
PYTHONPATH=/app python migrations/add_audit_fields.py
PYTHONPATH=/app python migrations/add_itpv_minus_refund.py
PYTHONPATH=/app python scripts/backfill_itpv_minus_refund.py
```

## Creating New Migrations

1. Create migration file in `migrations/` directory
2. Follow the pattern of existing migrations
3. Include proper path setup at the beginning:
```python
import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
```

## Migration Checklist

- [ ] Test migration locally first
- [ ] Back up production database before running
- [ ] Run migration during low traffic period
- [ ] Verify migration success in logs
- [ ] Test application endpoints after migration
- [ ] Monitor for any errors post-migration