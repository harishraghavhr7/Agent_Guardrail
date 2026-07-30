from datetime import datetime

from sqlalchemy.orm import Session

from app.database.hitl_model import HITLRequestDB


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

        db.add(request)
        db.commit()
        db.refresh(request)

        return request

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