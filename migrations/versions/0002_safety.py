from alembic import op
import sqlalchemy as sa
revision="0002"; down_revision="0001"
def upgrade():
    op.add_column("training_sessions",sa.Column("safety_status",sa.String(12),nullable=False,server_default="clear"))
    when=lambda n:sa.Column(n,sa.DateTime(timezone=True),nullable=False)
    fk=lambda n,t:sa.Column(n,sa.Uuid(),sa.ForeignKey(t+".id",ondelete="CASCADE"),nullable=False)
    op.create_table("safety_events",sa.Column("id",sa.Uuid(),primary_key=True),when("created_at"),when("updated_at"),
        fk("session_id","training_sessions"),fk("message_id","messages"),
        sa.Column("category",sa.String(20),nullable=False),sa.Column("source",sa.String(10),nullable=False))
    op.create_index("ix_safety_events_session_id","safety_events",["session_id"])
def downgrade():
    op.drop_table("safety_events"); op.drop_column("training_sessions","safety_status")
