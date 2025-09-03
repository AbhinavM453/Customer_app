from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing_extensions import Annotated
from sqlalchemy.orm import Session
from fastapi.responses import RedirectResponse

import models
from database import engine, SessionLocal

router = APIRouter()

models.Base.metadata.create_all(bind=engine)


# ---------------- Dependency ----------------
def get_db():
    db = SessionLocal()  
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]


# ---------------- Schemas ----------------
class LoginBase(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    id: int
    username: str
    usertype: str
    message: str

    class Config:
        orm_mode = True


class UserProfileResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    dept: str
    salary: float
    usertype: str
    message: str

    class Config:
        orm_mode = True



# ---------------- Route ----------------
@router.post("/login", response_model=LoginResponse)
def login(data: LoginBase, db: Session = Depends(get_db)):
    login_entry = db.query(models.Login).filter(
        models.Login.username == data.username
    ).first()

    if not login_entry or login_entry.password != data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    return LoginResponse(
        id=login_entry.id,
        username=login_entry.username,
        usertype=login_entry.usertype,  # 👈 taken from DB
        message=f"login successful Welcome to {login_entry.usertype} Home"
    )


