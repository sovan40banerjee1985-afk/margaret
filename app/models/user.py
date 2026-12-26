import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class User(Row,Base):
    __tablename__="users"; display_name:Mapped[str]=col(String(100))
