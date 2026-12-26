import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class ResponseVerification(Row,Base):
    __tablename__="response_verifications"
    message_id:Mapped[uuid.UUID]=col(FK("messages.id",ondelete="CASCADE"),index=True)
    status:Mapped[str]=col(String(12)); checks:Mapped[list]=col(J)
    failure_reason:Mapped[str|None]=col(Text); regeneration_attempts:Mapped[int]=col(default=0)
