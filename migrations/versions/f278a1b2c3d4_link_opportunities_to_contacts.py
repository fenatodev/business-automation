'''Link opportunities to an optional tenant contact.

Revision ID: f278a1b2c3d4
Revises: e063a1b2c3d4

'''
from alembic import op
import sqlalchemy as sa

revision = "f278a1b2c3d4"
down_revision = "e063a1b2c3d4"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('opportunities') as batch_op:
        batch_op.add_column(sa.Column("lead_id", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("customer_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key("fk_opportunities_lead_id", "leads", ["lead_id"], ["id"])
        batch_op.create_foreign_key("fk_opportunities_customer_id", "customers", ["customer_id"], ["id"])
        batch_op.create_index("ix_opportunities_lead_id", ["lead_id"])
        batch_op.create_index("ix_opportunities_customer_id", ["customer_id"])
        batch_op.create_check_constraint("ck_opportunities_one_contact", "NOT (lead_id IS NOT NULL AND customer_id IS NOT NULL)")


def downgrade():
    with op.batch_alter_table('opportunities') as batch_op:
        batch_op.drop_constraint("ck_opportunities_one_contact", type_="check")
        batch_op.drop_index("ix_opportunities_customer_id")
        batch_op.drop_index("ix_opportunities_lead_id")
        batch_op.drop_constraint("fk_opportunities_customer_id", type_="foreignkey")
        batch_op.drop_constraint("fk_opportunities_lead_id", type_="foreignkey")
        batch_op.drop_column("customer_id")
        batch_op.drop_column("lead_id")
