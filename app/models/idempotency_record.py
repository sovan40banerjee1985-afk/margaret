import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class IdempotencyRecord(Row,Base):
    __tablename__="idempotency_records"
    session_id:Mapped[uuid.UUID]=sid()
    idempotency_key:Mapped[str]=col(String(100)); request_hash:Mapped[str]=col(String(64))
    status:Mapped[str]=col(String(12),default="processing")
    message_id:Mapped[uuid.UUID]=col(FK("messages.id",ondelete="CASCADE"))
    response_payload:Mapped[dict|None]=col(J)
    __table_args__=(Uq("session_id","idempotency_key"),Index("one_turn",  "session_id",unique=True,
        postgresql_where=text("status='processing'"),sqlite_where=text("status='processing'")))
