from datetime import datetime

from sqlalchemy.orm import Session

from app.database.hitl_model import HITLRequestDB
from app.core.logger import get_logger

logger = get_logger("app.database.hitl_repository")


class HITLRepository:

    def create(
        self,
        db: Session,
        request_id: str,
        user: str,
        tool: str,
        payload: str,
    ):

        request = HITLRequestDB(
            request_id=request_id,
            user=user,
            tool=tool,
            payload=payload,
            status="PENDING",
        )

        try:
            db.add(request)
            db.commit()
            db.refresh(request)
            return request
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to create HITL request in database: {str(e)}")
            raise e

    def get_all(self, db: Session):
        return db.query(HITLRequestDB).all()

    def get(self, db: Session, request_id: str):
        return (
            db.query(HITLRequestDB)
            .filter(HITLRequestDB.request_id == request_id)
            .first()
        )

    def approve(self, db: Session, request: HITLRequestDB):

        request.status = "APPROVED"
        request.approved_at = datetime.utcnow()

        db.commit()
        db.refresh(request)

        return request