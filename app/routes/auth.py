from fastapi import APIRouter, status, Depends, HTTPException ,status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.user import User
from datetime import datetime
import logging
#from app.schemas.auth import LoginRequest, LoginResponse
from ..schemas.auth import LoginRequest, LoginResponse
import bcrypt
from ..auth.jwt import create_access_token


logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"] 
)

def raiseError(e):
    logger.error(f"wrong details: {e}")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail = {
            "status": "error",
            "message": f"failed to create user: {e}",
            "timestamp": f"{datetime.utcnow()}"
        }
    )


def verified_password(plain_password: str, hashed_password: str) -> bool:
   
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))



@router.post("/auth", status_code=status.HTTP_200_OK)  
def login(login_request: LoginRequest, db: Session = Depends(get_db)):
    
    user = db.query(User).filter(User.email == login_request.email).first()
    if not user:
        raiseError("invalid email or password")

    password_valid = verified_password(login_request.password, user.password)

    if not password_valid:
        raiseError("invalid email or password")


    #generate access token 
    claims = {
        'sub':str(user.id),
        'email': user.email,
        'user_id': str(user.id)
    }

    try:
        access_token = create_access_token(claims)
    except Exception as e:
        raiseError((e, status.HTTP_500_INTERNAL_SERVER_ERROR, "failed to create access token") )

    return LoginResponse(
        access_token=access_token,
        email=user.email,
        user_id=user.id,
        token_type='bearer'
    )