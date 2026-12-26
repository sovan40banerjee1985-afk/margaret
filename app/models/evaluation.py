import uuid
from datetime import datetime
from sqlalchemy import CheckConstraint as Ck,DateTime,ForeignKey as FK,Index,String,Text,UniqueConstraint as Uq,text
from sqlalchemy.orm import Mapped,mapped_column as col,relationship
from app.core.base import Base,Row,J,now
from app.models.common import sid

class Evaluation(Row,Base):
    __tablename__="evaluations"
    session_id:Mapped[uuid.UUID]=sid(unique=True)
    status:Mapped[str]=col(String(12),default="completed"); overall_score:Mapped[int]
    criterion_scores:Mapped[dict]=col(J); strengths:Mapped[list]=col(J); improvement_areas:Mapped[list]=col(J); evidence:Mapped[list]=col(J)
    feedback:Mapped[str]=col(Text); evaluated_at:Mapped[datetime]=col(DateTime(timezone=True),default=now)
    __table_args__=(Ck("overall_score between 0 and 100"),)
