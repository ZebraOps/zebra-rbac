"""add component desc

Revision ID: 2f2ea56b3ff2
Revises: 85a1894334e8
Create Date: 2026-05-26 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2f2ea56b3ff2'
down_revision: Union[str, None] = '85a1894334e8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('components', sa.Column('comp_desc', sa.String(200), nullable=True, comment='描述'))


def downgrade() -> None:
    op.drop_column('components', 'comp_desc')
