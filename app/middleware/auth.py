from fastapi import Request, Depends, status, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from ..database import get_db
from datetime import datetime
#from ..auth.jwt import verify_token
from app.auth.jwt import verify_access_token
from ..models.user import User

def raiseError(e, status_code=status.HTTP_403_FORBIDDEN):
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail = {
            "status": "error",
            "message": e,
            "timestamp": f"{datetime.utcnow()}"
        }
    )


#Http bearer resposible for extracting Bearer token from authorization headers
security = HTTPBearer()


class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request, db: Session = Depends(get_db)):
        credentials: HTTPAuthorizationCredentials = await super().__call__(request)

        if credentials:
            if credentials.scheme != "Bearer":
                raiseError("Invalid authentication scheme. expected 'Bearer'.")

            return self.verify_jwt(credentials.credentials, db)
            
        else:
            raiseError("Invalid or expired token.")
        


    def verify_jwt(self, token: str, db: Session):
        try:
            payload = verify_access_token(token)
            user_id = payload.get('sub')

        
            if not user_id:
                return False
            
            user = db.query(User).filter(User.id == user_id).first()

            if not user:
                raiseError("User not found.")

            return user

        
        except Exception as e:
            raiseError("JWT verification failed.")



AuthMiddleware = JWTBearer()