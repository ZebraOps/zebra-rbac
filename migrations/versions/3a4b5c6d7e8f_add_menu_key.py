"""add menu key

Revision ID: 3a4b5c6d7e8f
Revises: 2f2ea56b3ff2
Create Date: 2025-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3a4b5c6d7e8f'
down_revision: Union[str, None] = '2f2ea56b3ff2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('menus', sa.Column('menu_key', sa.String(100), nullable=True, comment='菜单标识键'))
    op.create_index('ix_menus_menu_key', 'menus', ['menu_key'], unique=True)


def downgrade() -> None:
    op.drop_index('ix_menus_menu_key', table_name='menus')
    op.drop_column('menus', 'menu_key')
