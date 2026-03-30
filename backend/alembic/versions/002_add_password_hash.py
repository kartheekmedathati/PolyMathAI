"""Add password_hash to users

Revision ID: 002
Revises: 001
Create Date: 2026-03-30
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.String(255), nullable=True))
    # Make oauth_provider and oauth_id nullable for local users
    op.alter_column("users", "oauth_provider", existing_type=sa.String(50), server_default="local")
    op.alter_column("users", "oauth_id", existing_type=sa.String(255), server_default="")


def downgrade() -> None:
    op.drop_column("users", "password_hash")
