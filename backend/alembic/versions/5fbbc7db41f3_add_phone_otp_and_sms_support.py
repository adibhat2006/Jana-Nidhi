"""add phone otp and sms support

Revision ID: 5fbbc7db41f3
Revises: 5084c2cecea2
Create Date: 2026-12-30 20:21:13.487066

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "5fbbc7db41f3"
down_revision: str | Sequence[str] | None = "5084c2cecea2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "otp_codes",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("phone_number", sa.String(length=20), nullable=False),
        sa.Column("code_hash", sa.String(length=255), nullable=False),
        sa.Column("purpose", sa.String(length=16), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("used", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_otp_codes_phone_number"), "otp_codes", ["phone_number"], unique=False
    )

    with op.batch_alter_table("reminders") as batch_op:
        batch_op.add_column(
            sa.Column("phone_number", sa.String(length=20), nullable=True)
        )
        batch_op.alter_column(
            "email", existing_type=sa.VARCHAR(length=255), nullable=True
        )

    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("phone_number", sa.String(length=20), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "preferred_channel",
                sa.String(length=16),
                nullable=False,
                server_default="email",
            )
        )
        batch_op.alter_column(
            "email", existing_type=sa.VARCHAR(length=255), nullable=True
        )
        batch_op.alter_column(
            "password_hash", existing_type=sa.VARCHAR(length=255), nullable=True
        )
        batch_op.create_index(
            batch_op.f("ix_users_phone_number"), ["phone_number"], unique=True
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_index(batch_op.f("ix_users_phone_number"))
        batch_op.alter_column(
            "password_hash", existing_type=sa.VARCHAR(length=255), nullable=False
        )
        batch_op.alter_column(
            "email", existing_type=sa.VARCHAR(length=255), nullable=False
        )
        batch_op.drop_column("preferred_channel")
        batch_op.drop_column("phone_number")

    with op.batch_alter_table("reminders") as batch_op:
        batch_op.alter_column(
            "email", existing_type=sa.VARCHAR(length=255), nullable=False
        )
        batch_op.drop_column("phone_number")

    op.drop_index(op.f("ix_otp_codes_phone_number"), table_name="otp_codes")
    op.drop_table("otp_codes")
