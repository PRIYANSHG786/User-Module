"""Make is_active non-nullable with default

Revision ID: 80afc83b8b05
Revises: ca9d37a77d08
Create Date: 2025-10-27 18:40:36.601106

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '80afc83b8b05'
down_revision: Union[str, Sequence[str], None] = 'ca9d37a77d08'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # Fill NULLs first
    op.execute("UPDATE users SET is_active = TRUE WHERE is_active IS NULL")
    
    # Then make the column NOT NULL
    op.alter_column('users', 'is_active',
               existing_type=sa.Boolean(),
               nullable=False,
               server_default='true')

def downgrade():
    op.alter_column('users', 'is_active',
               existing_type=sa.Boolean(),
               nullable=True,
               server_default=None)
