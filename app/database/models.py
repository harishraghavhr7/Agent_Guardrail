from sqlalchemy import Column
from sqlalchemy import String
from sqlalchemy import DateTime
from sqlalchemy import Float

from app.database.database import Base
from app.database.confidential_access_model import ConfidentialAccessLogDB
from app.database.hitl_model import HITLRequestDB


class AuditLogDB(Base):

    __tablename__ = "audit_logs"

    request_id = Column(String, primary_key=True)

    user = Column(String)

    tool = Column(String)

    decision = Column(String)

    matched_rule = Column(String)

    reason = Column(String)

    execution_time = Column(Float)

    timestamp = Column(DateTime)

    @property
    def execution_time_ms(self) -> float:
        return self.execution_time