"""add users table and reminder user_id

Revision ID: 99c05bf4e747
Revises: 9daf8b70c3ef
Create Date: 2026-12-26 09:53:52.235849

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "99c05bf4e747"
down_revision: str | Sequence[str] | None = "9daf8b70c3ef"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("preferred_lang", sa.String(length=8), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    with op.batch_alter_table("reminders") as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_index(
            batch_op.f("ix_reminders_user_id"), ["user_id"], unique=False
        )
        batch_op.create_foreign_key(
            "fk_reminders_user_id_users",
            "users",
            ["user_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("reminders") as batch_op:
        batch_op.drop_constraint("fk_reminders_user_id_users", type_="foreignkey")
        batch_op.drop_index(batch_op.f("ix_reminders_user_id"))
        batch_op.drop_column("user_id")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
