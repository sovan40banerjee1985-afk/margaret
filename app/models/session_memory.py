import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class SessionMemory(Row,Base):
    __tablename__="session_memories"
    session_id:Mapped[uuid.UUID]=sid(unique=True)
    summary:Mapped[str]=col(Text,default=""); current_state:Mapped[dict]=col(J); important_events:Mapped[list]=col(J,default=list)
    recent_turn_count:Mapped[int]=col(default=0)
    last_processed_sequence:Mapped[int]=col(default=0); summarized_through_sequence:Mapped[int]=col(default=0)
