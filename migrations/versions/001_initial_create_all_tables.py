"""Initial migration - create all tables

Revision ID: 001_initial
Revises:
Create Date: 2024-01-15 10:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade database schema."""
    # Create rate_cases table
    op.create_table('rate_cases',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('case_number', sa.String(length=50), nullable=True),
        sa.Column('utility_name', sa.String(length=255), nullable=False),
        sa.Column('filing_date', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False, default='draft'),
        sa.Column('priority', sa.String(length=50), nullable=False, default='medium'),
        sa.Column('state', sa.String(length=2), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Create cost_studies table
    op.create_table('cost_studies',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('methodology', sa.Text(), nullable=False),
        sa.Column('rate_case_id', sa.UUID(), nullable=True),
        sa.Column('author', sa.String(length=255), nullable=False),
        sa.Column('review_status', sa.String(length=50), nullable=False, default='draft'),
        sa.Column('version', sa.Integer(), nullable=False, default=1),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['rate_case_id'], ['rate_cases.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create analyses table
    op.create_table('analyses',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('result', sa.Text(), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('metadata', sa.Text(), nullable=False, default='{}'),
        sa.Column('rate_case_id', sa.UUID(), nullable=True),
        sa.Column('cost_study_id', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['cost_study_id'], ['cost_studies.id'], ),
        sa.ForeignKeyConstraint(['rate_case_id'], ['rate_cases.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create users table
    op.create_table('users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, default=False),
        sa.Column('role', sa.String(length=50), nullable=False, default='user'),
        sa.Column('last_login', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )

    # Create audit_logs table
    op.create_table('audit_logs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=True),
        sa.Column('action', sa.String(length=50), nullable=False),
        sa.Column('resource_type', sa.String(length=50), nullable=False),
        sa.Column('resource_id', sa.UUID(), nullable=True),
        sa.Column('details', sa.Text(), nullable=False, default='{}'),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes for better performance
    op.create_index(op.f('ix_rate_cases_status'), 'rate_cases', ['status'], unique=False)
    op.create_index(op.f('ix_rate_cases_utility_name'), 'rate_cases', ['utility_name'], unique=False)
    op.create_index(op.f('ix_rate_cases_state'), 'rate_cases', ['state'], unique=False)
    op.create_index(op.f('ix_rate_cases_created_at'), 'rate_cases', ['created_at'], unique=False)

    op.create_index(op.f('ix_cost_studies_rate_case_id'), 'cost_studies', ['rate_case_id'], unique=False)
    op.create_index(op.f('ix_cost_studies_author'), 'cost_studies', ['author'], unique=False)
    op.create_index(op.f('ix_cost_studies_review_status'), 'cost_studies', ['review_status'], unique=False)

    op.create_index(op.f('ix_analyses_provider'), 'analyses', ['provider'], unique=False)
    op.create_index(op.f('ix_analyses_rate_case_id'), 'analyses', ['rate_case_id'], unique=False)
    op.create_index(op.f('ix_analyses_cost_study_id'), 'analyses', ['cost_study_id'], unique=False)

    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)

    op.create_index(op.f('ix_audit_logs_user_id'), 'audit_logs', ['user_id'], unique=False)
    op.create_index(op.f('ix_audit_logs_action'), 'audit_logs', ['action'], unique=False)
    op.create_index(op.f('ix_audit_logs_resource_type'), 'audit_logs', ['resource_type'], unique=False)


def downgrade() -> None:
    """Downgrade database schema."""
    # Drop indexes
    op.drop_index(op.f('ix_audit_logs_resource_type'), table_name='audit_logs')
    op.drop_index(op.f('ix_audit_logs_action'), table_name='audit_logs')
    op.drop_index(op.f('ix_audit_logs_user_id'), table_name='audit_logs')

    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')

    op.drop_index(op.f('ix_analyses_cost_study_id'), table_name='analyses')
    op.drop_index(op.f('ix_analyses_rate_case_id'), table_name='analyses')
    op.drop_index(op.f('ix_analyses_provider'), table_name='analyses')

    op.drop_index(op.f('ix_cost_studies_review_status'), table_name='cost_studies')
    op.drop_index(op.f('ix_cost_studies_author'), table_name='cost_studies')
    op.drop_index(op.f('ix_cost_studies_rate_case_id'), table_name='cost_studies')

    op.drop_index(op.f('ix_rate_cases_created_at'), table_name='rate_cases')
    op.drop_index(op.f('ix_rate_cases_state'), table_name='rate_cases')
    op.drop_index(op.f('ix_rate_cases_utility_name'), table_name='rate_cases')
    op.drop_index(op.f('ix_rate_cases_status'), table_name='rate_cases')

    # Drop tables
    op.drop_table('audit_logs')
    op.drop_table('users')
    op.drop_table('analyses')
    op.drop_table('cost_studies')
    op.drop_table('rate_cases')