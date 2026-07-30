from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import DateTime
import datetime

from app.database.database import Base


class ConfidentialAccessLogDB(Base):

    __tablename__ = "confidential_access_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)

    request_id = Column(String, nullable=False)

    user = Column(String, nullable=False)

    tool = Column(String, nullable=False)

    file_path = Column(String, nullable=False)

    decision = Column(String, nullable=True)

    status = Column(String, nullable=False)

    timestamp = Column(DateTime, default=datetime.datetime.utcnow)