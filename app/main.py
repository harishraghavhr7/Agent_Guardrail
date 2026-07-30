from fastapi import FastAPI
from app.services.policy_service import PolicyService
from app.engine.policy_engine import PolicyEngine

from app.api.routes import router


from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

policy_service = PolicyService()
engine = PolicyEngine(policy_service)



app.include_router(router)