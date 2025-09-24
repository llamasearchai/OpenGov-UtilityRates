"""Add state column to rate_cases and backfill

Revision ID: 002_add_state
Revises: 001_initial
Create Date: 2025-09-24 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002_add_state'
down_revision: Union[str, None] = '001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade database schema by adding state to rate_cases."""
    # Add column as nullable to support SQLite without table rebuild
    op.add_column('rate_cases', sa.Column('state', sa.String(length=2), nullable=True))

    # Backfill existing rows with default 'CA' to maintain non-null invariant at app level
    op.execute("UPDATE rate_cases SET state = 'CA' WHERE state IS NULL")

    # Create index for queries by state
    op.create_index(op.f('ix_rate_cases_state'), 'rate_cases', ['state'], unique=False)


def downgrade() -> None:
    """Downgrade database schema by removing state from rate_cases."""
    op.drop_index(op.f('ix_rate_cases_state'), table_name='rate_cases')
    op.drop_column('rate_cases', 'state')


