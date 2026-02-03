"""add provider api keys

Revision ID: 0002_provider_api_keys
Revises: 0001_initial
Create Date: 2026-02-03
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0002_provider_api_keys"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "provider_api_keys",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("tenants.id"), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("key_prefix", sa.String(length=20), nullable=False),
        sa.Column("encrypted_key", sa.String(length=500), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("last_used_at", sa.DateTime(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
    )
    op.create_index("ix_provider_api_keys_tenant_id", "provider_api_keys", ["tenant_id"])
    op.create_index("ix_provider_api_keys_key_prefix", "provider_api_keys", ["key_prefix"])
    op.create_index("ix_provider_api_keys_provider", "provider_api_keys", ["provider"])


def downgrade():
    op.drop_index("ix_provider_api_keys_provider", table_name="provider_api_keys")
    op.drop_index("ix_provider_api_keys_key_prefix", table_name="provider_api_keys")
    op.drop_index("ix_provider_api_keys_tenant_id", table_name="provider_api_keys")
    op.drop_table("provider_api_keys")
