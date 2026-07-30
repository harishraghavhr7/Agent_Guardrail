from sqlalchemy.orm import Session
from app.database.confidential_access_model import ConfidentialAccessLogDB


class ConfidentialAccessRepository:

    def create(self, db: Session, log: ConfidentialAccessLogDB) -> ConfidentialAccessLogDB:

        db.add(log)

        db.commit()

        db.refresh(log)

        return log

    def get_all(self, db: Session) -> list[ConfidentialAccessLogDB]:

        return db.query(ConfidentialAccessLogDB).all()