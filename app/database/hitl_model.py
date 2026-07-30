from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from app.database.database import Base


class HITLRequestDB(Base):
    __tablename__ = "hitl_requests"

    id = Column(Integer, primary_key=True, index=True)

    request_id = Column(String, unique=True, nullable=False)

    user = Column(String, nullable=False)

    tool = Column(String, nullable=False)

    payload = Column(String, nullable=False)

    status = Column(String, default="PENDING")

    created_at = Column(DateTime, default=datetime.utcnow)

    approved_at = Column(DateTime, nullable=True)