"""Store the delivery window of a run planned from stock (DEC-14)."""

from alembic import op
from sqlalchemy import Column, Integer

revision = "0011_delivery_window"
down_revision = "0010_distance_source"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "Ejecuciones",
        Column("PlazoEntregaDias", Integer(), nullable=True),
    )
    op.create_check_constraint(
        "CK_Ejecuciones_PlazoEntrega",
        "Ejecuciones",
        "PlazoEntregaDias IS NULL OR PlazoEntregaDias BETWEEN 1 AND 30",
    )


def downgrade() -> None:
    op.drop_constraint("CK_Ejecuciones_PlazoEntrega", "Ejecuciones")
    op.drop_column("Ejecuciones", "PlazoEntregaDias")
