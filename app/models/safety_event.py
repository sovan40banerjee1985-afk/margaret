import uuid
from sqlalchemy import ForeignKey as FK,String
from sqlalchemy.orm import Mapped,mapped_column as col
from app.core.base import Base,Row
from app.models.common import sid
class SafetyEvent(Row,Base):
    __tablename__="safety_events"
    session_id:Mapped[uuid.UUID]=sid(index=True)
    message_id:Mapped[uuid.UUID]=col(FK("messages.id",ondelete="CASCADE"))
    category:Mapped[str]=col(String(20)); source:Mapped[str]=col(String(10))
