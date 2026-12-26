import uuid
from datetime import datetime,timezone
from sqlalchemy import JSON,DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column as col
J=JSON().with_variant(JSONB,"postgresql")
now=lambda:datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class Row:
    id:Mapped[uuid.UUID]=col(primary_key=True,default=uuid.uuid4)
    created_at:Mapped[datetime]=col(DateTime(timezone=True),default=now)
    updated_at:Mapped[datetime]=col(DateTime(timezone=True),default=now,onupdate=now)
