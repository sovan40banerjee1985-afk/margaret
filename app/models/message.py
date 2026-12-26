import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class Message(Row,Base):
    __tablename__="messages"
    session_id:Mapped[uuid.UUID]=sid()
    turn_number:Mapped[int]; sequence_number:Mapped[int]
    role:Mapped[str]=col(String(10)); message_type:Mapped[str]=col(String(20),default="text"); content:Mapped[str]=col(Text)
    message_metadata:Mapped[dict]=col("metadata",J,default=dict)
    __table_args__=(Uq("session_id","sequence_number"),Ck("role in ('student','margaret','system')"))
