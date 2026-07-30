from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.services.policy_service import PolicyService
from app.engine.policy_engine import PolicyEngine
from app.database.database import engine
from app.database.models import Base
from app.api.routes import router
from app.core.config import get_settings
from app.core.logger import get_logger

settings = get_settings()
logger = get_logger("app.main")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

Base.metadata.create_all(bind=engine)

policy_service = PolicyService()
engine = PolicyEngine(policy_service)


@app.exception_handler(OperationalError)
def db_exception_handler(request: Request, exc: OperationalError):
    logger.error(f"Database connection error: {str(exc)}")
    return JSONResponse(
        status_code=503,
        content={"detail": "Service Unavailable: Database connection failed."}
    )


from fastapi.staticfiles import StaticFiles

@app.exception_handler(Exception)
def generic_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error: An unexpected error occurred."}
    )


app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(router)