from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

class Email(Base):
    __tablename__ = "emails"
    
    id : Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )
    
    sender: Mapped[str] = mapped_column(
        String(254),
        nullable=False
    )
    
    subject: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )
    
    body: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )
    
    priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )
    
    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )