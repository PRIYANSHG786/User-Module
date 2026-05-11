"""add new fields to users table

Revision ID: 1a86f5771315
Revises: 80afc83b8b05
Create Date: 2025-10-30 11:48:32.724890
"""

from alembic import op
import sqlalchemy as sa


# Revision identifiers, used by Alembic.
revision = '1a86f5771315'  # keep the actual ID that Alembic generated
down_revision = '80afc83b8b05'  # ID of your previous migration
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('phone_no', sa.String(), nullable=True))
        batch_op.add_column(sa.Column('full_name', sa.String(), nullable=True))
        batch_op.add_column(sa.Column('profile_picture', sa.String(), nullable=True))
        batch_op.add_column(sa.Column('is_verified', sa.Boolean(), nullable=False, server_default=sa.text('false')))
        batch_op.add_column(sa.Column('verification_token', sa.String(), nullable=True))


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('verification_token')
        batch_op.drop_column('is_verified')
        batch_op.drop_column('profile_picture')
        batch_op.drop_column('full_name')
        batch_op.drop_column('phone_no')
