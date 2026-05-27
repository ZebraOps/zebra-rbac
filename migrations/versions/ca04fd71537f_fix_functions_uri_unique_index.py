"""fix_functions_uri_unique_index

Revision ID: ca04fd71537f
Revises: 3a4b5c6d7e8f
Create Date: 2026-05-26 20:24:42.980823

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ca04fd71537f'
down_revision: Union[str, None] = '3a4b5c6d7e8f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 将 uri 列上的唯一索引改为普通索引（同一 URI 可有多个 HTTP 方法）
    op.drop_index('ix_functions_uri', table_name='functions')
    op.create_index('ix_functions_uri', 'functions', ['uri'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_functions_uri', table_name='functions')
    op.create_index('ix_functions_uri', 'functions', ['uri'], unique=True)
