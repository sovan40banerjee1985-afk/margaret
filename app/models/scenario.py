import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class Scenario(Row,Base):
    __tablename__="scenarios"
    name:Mapped[str]=col(String(120)); slug:Mapped[str]=col(String(80)); description:Mapped[str]=col(Text); objective:Mapped[str]=col(Text)
    initial_persona:Mapped[dict]=col(J); initial_state:Mapped[dict]=col(J)
    difficulty:Mapped[str]=col(String(20)); version:Mapped[int]=col(default=1); is_active:Mapped[bool]=col(default=True)
    __table_args__=(Uq("slug","version"),)
