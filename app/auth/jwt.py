import os
from jose import jwt, JWTError
import bcrypt
from typing import Optional
from datetime import timedelta, datetime

SECRET_KEY = os.getenv('JWT_SECRET_KEY', '86ed2070e2d3319ce6dfcc1db7ae0785b6cf829dd961fbd4446317bff4882b28')
ALGORITHM = os.getenv('JWL_ALOGRITH', 'HS256')
ACCESS_TOKEN_EXPIRATION = os.getenv('JWT_EXPIRATION_TIME', 60)  # in minutes


def verified_password(plain_password: str, hashed_password: str) -> bool:
    plain_password = plain_password.encode('utf-8')
    return bcrypt.checkpw(plain_password, hashed_password)



def create_access_token(claims: dict, expires_delta: Optional[timedelta] = None):
    try:
        if expires_delta:
            expiration_time = datetime.utcnow() + expires_delta
        else:
            expiration_time = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRATION)


        claims.update({"exp": expiration_time})

        return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)
    except JWTError as e:
        raise e
    



def verify_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
    except JWTError as e:
        raise e
    

