"""user favorites

Revision ID: 7c1f4a9b2e35
Revises: ca04fd71537f
Create Date: 2026-12-01

个人菜单收藏：按用户存，key 指向 menus.menu_key，sort_order 即用户拖拽顺序。
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7c1f4a9b2e35'
down_revision: Union[str, None] = 'ca04fd71537f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'user_favorites',
        sa.Column('favorite_id', sa.Integer(), autoincrement=True, nullable=False, comment='收藏主键'),
        sa.Column('user_id', sa.Integer(), nullable=False, comment='收藏归属用户'),
        sa.Column('menu_key', sa.String(length=64), nullable=False, comment='菜单 key（menus.menu_key）'),
        sa.Column('sort_order', sa.Integer(), nullable=False, server_default='0', comment='用户排序位置，小在前'),
        sa.Column('ctime', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.user_id'], ),
        sa.PrimaryKeyConstraint('favorite_id'),
        sa.UniqueConstraint('user_id', 'menu_key', name='uq_user_favorite'),
    )
    op.create_index('ix_user_favorites_user_id', 'user_favorites', ['user_id'])


def downgrade() -> None:
    op.drop_index('ix_user_favorites_user_id', table_name='user_favorites')
    op.drop_table('user_favorites')
