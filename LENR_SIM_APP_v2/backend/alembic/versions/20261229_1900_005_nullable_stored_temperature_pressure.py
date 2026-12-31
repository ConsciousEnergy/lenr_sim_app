"""Allow missing stored temperature and pressure to stay null.

Revision ID: 005
Revises: 004
Create Date: 2026-12-29

Persist must not invent 300 K or 101325 Pa when a run omitted those values.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "005"
down_revision: Union[str, None] = "004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("experiments") as batch:
        batch.alter_column(
            "temperature_k",
            existing_type=sa.Float(),
            nullable=True,
            server_default=None,
        )
        batch.alter_column(
            "pressure_bar",
            existing_type=sa.Float(),
            nullable=True,
            server_default=None,
        )
    with op.batch_alter_table("theory_runs") as batch:
        batch.alter_column(
            "temperature_k",
            existing_type=sa.Float(),
            nullable=True,
            server_default=None,
        )
        batch.alter_column(
            "pressure_pa",
            existing_type=sa.Float(),
            nullable=True,
            server_default=None,
        )


def downgrade() -> None:
    with op.batch_alter_table("theory_runs") as batch:
        batch.alter_column(
            "pressure_pa",
            existing_type=sa.Float(),
            nullable=False,
            server_default="101325.0",
        )
        batch.alter_column(
            "temperature_k",
            existing_type=sa.Float(),
            nullable=False,
            server_default="300.0",
        )
    with op.batch_alter_table("experiments") as batch:
        batch.alter_column(
            "pressure_bar",
            existing_type=sa.Float(),
            nullable=False,
            server_default="1.0",
        )
        batch.alter_column(
            "temperature_k",
            existing_type=sa.Float(),
            nullable=False,
            server_default="300.0",
        )
