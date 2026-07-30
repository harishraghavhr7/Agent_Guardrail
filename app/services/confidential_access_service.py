from datetime import datetime
from sqlalchemy.orm import Session
from app.database.confidential_access_model import ConfidentialAccessLogDB
from app.database.confidential_access_repository import ConfidentialAccessRepository


class ConfidentialAccessService:

    def __init__(self):

        self.repo = ConfidentialAccessRepository()

    def log_access(self, db: Session, request_id: str, user: str, tool: str, file_path: str, decision: str, status: str) -> ConfidentialAccessLogDB:

        log_entry = ConfidentialAccessLogDB(

            request_id=request_id,

            user=user,

            tool=tool,

            file_path=file_path,

            decision=decision,

            status=status,

            timestamp=datetime.utcnow()

        )

        return self.repo.create(db, log_entry)

    def get_all_logs(self, db: Session) -> list[ConfidentialAccessLogDB]:

        return self.repo.get_all(db)