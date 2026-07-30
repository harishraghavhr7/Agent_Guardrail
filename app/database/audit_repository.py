from sqlalchemy.orm import Session

from app.database.models import AuditLogDB


class AuditRepository:

    def save(self, db: Session, audit: AuditLogDB):

        db.add(audit)

        db.commit()

        db.refresh(audit)

        return audit

    def get_all(self, db: Session) -> list[AuditLogDB]:

        return db.query(AuditLogDB).all()