from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.orm import Session
from ..schemas.user import UserCreateRequest
from ..database import get_db
from ..models.user import User
from ..schemas.user import User as UserResponse, UserPatchRequest
from ..middleware.auth import AuthMiddleware
from datetime import datetime
import logging
import bcrypt
import pymysql
from typing import List

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me", status_code=status.HTTP_200_OK response_model=UserResponse)
def get_current_user(current_user= Depends(AuthMiddleware)):
    return current_user

@router.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def create(user_request: UserCreateRequest, db: Session = Depends(get_db)):

    userExists = db.query(User).filter(
        (user_request.email == User.email) | (user_request.phone == User.phone)
    ).first()

    if userExists:
        raiseError("email or phone already exists")
    
    salts = bcrypt.gensalt(rounds=12)
    hashed_password = bcrypt.hashpw(user_request.password.encode('utf-8'), salts)
    
    new_user = User(
        **user_request.dict(exclude={"password", "confirm_password", "gender", "category"}),
        password=hashed_password.decode(),
        gender = user_request.gender.value,
        category = user_request.category.value
    )

    try:  
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user
    except pymysql.DataError as e:
        raiseError(e)
    except Exception as e:
        raiseError(e)

def raiseError(e):
    logger.error(f"failed to create record error: {e}")
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail = {
            "status": "error",
            "message": f"failed to create user: {e}",
            "timestamp": f"{datetime.utcnow()}"
        }
    )




@router.get("/users", status_code=status.HTTP_200_OK, response_model=List[UserResponse])
def all_users(db: Session = Depends(get_db)):
    #users = db.query(User).all()
    return db.query(User).all()
   



@router.get("/users/{user_id}", status_code=status.HTTP_200_OK, response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = {
                "status": "error",
                "message": "user not found",
                "timestamp": f"{datetime.utcnow()}"
            }
        )
    
    return user


@router.patch("/users/{user_id}", status_code=status.HTTP_200_OK)
def update_user(user_id: int, user_request: UserPatchRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = {
                "status": "error",
                "message": "user not found",
                "timestamp": f"{datetime.utcnow()}"
            }
        )
    
    for var, value in vars(user_request).items():
        if value is not None:
            setattr(user, var, value)
            logger.info(f"updating {var} to {value}")
    
    try:
        logger.info(f"updating user with id {user_id}")
        db.commit()
        logger.info(f"user with id {user_id} updated successfully")
        db.refresh(user)

        updated_user = UserPatchRequest(
            name=user.name,
            phone=user.phone,
            email=user.email,
            location=user.location,
            gender=user.gender,
            category=user.category  
            
        )
        return updated_user
    except pymysql.DataError as e:
        raiseError(e)
    except Exception as e:
        raiseError(e)


@router.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = {
                "status": "error",
                "message": "user not found",
                "timestamp": f"{datetime.utcnow()}"
            }
        )
    
    try:
        db.delete(user)
        db.commit()
        return {
            "status": "success",
            "message": f"user with id {user_id} deleted successfully",
            "timestamp": f"{datetime.utcnow()}"
        }
    except Exception as e:
        raiseError(e)