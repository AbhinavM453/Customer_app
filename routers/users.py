from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing_extensions import Annotated

import models
from database import engine, SessionLocal
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

router = APIRouter()

models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()  
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


class UserBase(BaseModel):
    name: str
    email: str
    phone: str
    dept: str
    password: str

class UserUpdate(BaseModel):
    name: str
    email: str
    phone: str
    dept: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    dept: Optional[str]
    usertype: Optional[str]
    message: Optional[str]

    class Config:
        orm_mode = True


    class Config:
        orm_mode = True


@router.post("/registeruser/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserBase, db: Session = Depends(get_db)):

    # Create login first
    new_login = models.Login(
        username=user.email,
        password=user.password,
        usertype="user"
    )
    db.add(new_login)
    db.commit()
    db.refresh(new_login)  # important to get the ID

    # Create user
    new_user = models.User(
        name=user.name,
        email=user.email,
        phone=user.phone,
        dept=user.dept,
        login_id=new_login.id
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Return response model
    return UserResponse(
        id=new_user.id,
        name=new_user.name,
        email=new_user.email,
        phone=new_user.phone,
        dept=new_user.dept,
        usertype="user",  # required by response_model
        message="User registered successfully"  # required by response_model
    )


@router.get("/users")
def users(db: db_dependency):
    users = db.query(models.User).all()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "dept": u.dept,
            "usertype": "user",
            "message": "Success"
        }
        for u in users
    ]


@router.get("/users/{user_id}",response_model=UserResponse,status_code=status.HTTP_200_OK)
def getoneuser(db: db_dependency, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not Found")
    return user


@router.put("/editusers/{user_id}", response_model=UserResponse)
def update_staff(user_id: int, updated_staff: UserUpdate, db: db_dependency):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="No User found")
    
    db_user.name = updated_staff.name
    db_user.email = updated_staff.email
    db_user.phone = updated_staff.phone
    db_user.dept = updated_staff.dept

    login = db.query(models.Login).filter(models.Login.id == db_user.login_id).first()
    if login:
        login.username = updated_staff.email

    db.commit()
    db.refresh(db_user)

    return {
        "id": db_user.id,
        "name": db_user.name,
        "email": db_user.email,
        "phone": db_user.phone,
        "dept": db_user.dept,
        "usertype": login.usertype if login else "user",
        "message": "Profile updated successfully"
    }



@router.delete("/delusers/{user_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_user(db: db_dependency,user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="User not Found")
    
    login = db.query(models.Login).filter(models.Login.id == user.login_id).first()
    if login:
        db.delete(login)
 
    db.delete(user)
    db.commit()
    return None


@router.get("/userprofile/{login_id}", response_model=UserResponse)
def view_profile(login_id: int, db: Session = Depends(get_db)):
    # fetch login entry
    login_entry = db.query(models.Login).filter(models.Login.id == login_id).first()
    if not login_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Login not found"
        )

    # fetch user profile
    profile = db.query(models.User).filter(models.User.login_id == login_id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )

    return UserResponse(
        id=profile.id,
        name=profile.name,
        email=profile.email,
        phone=profile.phone,
        dept=profile.dept,
        usertype=login_entry.usertype,
        message=f"{login_entry.usertype.capitalize()} profile fetched successfully!"
    )