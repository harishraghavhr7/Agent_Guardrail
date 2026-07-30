from datetime import datetime

from app.database.models import AuditLogDB
from app.database.audit_repository import AuditRepository


class AuditService:

    def __init__(self):

        self.repo = AuditRepository()

    def log(

        self,

        db,

        request_id,

        tool,

        user,

        decision,

        matched_rule,

        reason,

        execution_time_ms,

    ):

        audit = AuditLogDB(

            request_id=request_id,

            tool=tool,

            user=user,

            decision=decision,

            matched_rule=matched_rule,

            reason=reason,

            execution_time=execution_time_ms,

            timestamp=datetime.utcnow(),

        )

        self.repo.save(db, audit)

    def get_logs(self, db):

        return self.repo.get_all(db)