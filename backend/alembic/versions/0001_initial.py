"""initial tables"""
from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('documents', sa.Column('id', sa.String(), nullable=False), sa.Column('filename', sa.String(), nullable=False), sa.Column('sha256', sa.String(), nullable=False), sa.Column('chunk_count', sa.Integer(), nullable=False), sa.PrimaryKeyConstraint('id'), sa.UniqueConstraint('sha256'))
    op.create_table('chunks', sa.Column('id', sa.String(), nullable=False), sa.Column('document_id', sa.String(), nullable=False), sa.Column('filename', sa.String(), nullable=False), sa.Column('page_number', sa.Integer(), nullable=False), sa.Column('text', sa.Text(), nullable=False), sa.PrimaryKeyConstraint('id'))
    op.create_index('ix_chunks_document_id', 'chunks', ['document_id'])


def downgrade():
    op.drop_index('ix_chunks_document_id', table_name='chunks')
    op.drop_table('chunks')
    op.drop_table('documents')
