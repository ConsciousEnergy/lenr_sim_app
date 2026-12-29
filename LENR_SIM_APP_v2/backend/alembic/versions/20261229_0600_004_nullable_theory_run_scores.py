"""Allow missing theory-run summary scores to stay null.

Revision ID: 004
Revises: 003
Create Date: 2026-12-29

Pack import must not invent combined_enhancement 1.0 or heat/score 0.0.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("theory_runs") as batch:
        batch.alter_column("combined_enhancement", existing_type=sa.Float(), nullable=True)
        batch.alter_column("total_energy_watts", existing_type=sa.Float(), nullable=True)
        batch.alter_column("top_theory_score", existing_type=sa.Float(), nullable=True)


def downgrade() -> None:
    with op.batch_alter_table("theory_runs") as batch:
        batch.alter_column("combined_enhancement", existing_type=sa.Float(), nullable=False)
        batch.alter_column("total_energy_watts", existing_type=sa.Float(), nullable=False)
        batch.alter_column("top_theory_score", existing_type=sa.Float(), nullable=False)
