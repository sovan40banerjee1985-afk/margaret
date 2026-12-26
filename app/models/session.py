import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class TrainingSession(Row,Base):
    __tablename__="training_sessions"
    user_id:Mapped[uuid.UUID]=col(FK("users.id",ondelete="RESTRICT"),index=True)
    scenario_id:Mapped[uuid.UUID]=col(FK("scenarios.id",ondelete="RESTRICT"),index=True)
    status:Mapped[str]=col(String(12),default="active")
    started_at:Mapped[datetime]=col(DateTime(timezone=True),default=now)
    safety_status:Mapped[str]=col(String(12),default="clear",server_default="clear")
    ended_at:Mapped[datetime|None]=col(DateTime(timezone=True))
    scenario:Mapped["Scenario"]=relationship()
    messages:Mapped[list["Message"]]=relationship(order_by="Message.sequence_number",cascade="all, delete-orphan",passive_deletes=True)
    __table_args__=(Ck("status in ('active','completed','failed')"),)
