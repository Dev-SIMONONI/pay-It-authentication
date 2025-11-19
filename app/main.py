from fastapi import FastAPI
from .database import engine
from .models.user import User
from .models.base import Base

from app.routes import user, auth
import logging

logger = logging.getLogger(__name__)

# craete db tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title = "PayIt App",
    version = "0.0.1",
    description = "market place..."
    )

app.include_router(user.router)

app.include_router(auth.router)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Hello world"
    }

