from fastapi import FastAPI
from app.services.policy_service import PolicyService
from app.engine.policy_engine import PolicyEngine
from app.database.database import engine
from app.database.models import Base
from app.api.routes import router


from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

Base.metadata.create_all(bind=engine)

policy_service = PolicyService()
engine = PolicyEngine(policy_service)



app.include_router(router)