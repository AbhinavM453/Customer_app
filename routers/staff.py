from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing_extensions import Annotated

import models
from database import engine, SessionLocal
from sqlalchemy.orm import Session

router = APIRouter()

models.Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()  
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

class StaffBase(BaseModel):
    name: str
    email: str
    phone: str
    dept: str
    salary: float
    password: str

class StaffResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    dept: Optional[str]
    salary: Optional[float]
    usertype: Optional[str]
    message: Optional[str]

    class Config:
        orm_mode = True

    

class StaffUpdate(BaseModel):
    name: str
    email: str
    phone: str
    dept: str
    salary: float
   

    class Config:
        orm_mode = True
        

@router.post("/registerstaff", response_model=StaffResponse, status_code=status.HTTP_201_CREATED)
def register_staff(staff: StaffBase, db: Session = Depends(get_db)):
    # Create login entry
    login_entry = models.Login(username=staff.email, password=staff.password, usertype="staff")
    db.add(login_entry)
    db.commit()
    db.refresh(login_entry)

    # Create staff entry
    staff_entry = models.Staff(
        name=staff.name,
        email=staff.email,
        phone=staff.phone,
        dept=staff.dept,
        salary=staff.salary,
        login_id=login_entry.id
    )
    db.add(staff_entry)
    db.commit()
    db.refresh(staff_entry)

    return StaffResponse(
        id=staff_entry.id,
        name=staff_entry.name,
        email=staff_entry.email,
        phone=staff_entry.phone,
        dept=staff_entry.dept,
        salary=staff_entry.salary,
        usertype="staff",
        message="Staff registered successfully!"
    )


@router.get("/staff")
def staffs(db: db_dependency):
    staff = db.query(models.Staff).all()
    if not staff:
        raise HTTPException(status_code=404, detail="No staff found")

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "dept": u.dept,
            "salary": u.salary,
            "usertype": "staff",
            "message": "Success"
        }
        for u in staff
    ]

@router.get("/staff/{staff_id}",response_model=StaffResponse,status_code=status.HTTP_200_OK)
def getonestaff(db: db_dependency, staff_id: int):
    staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not staff:   
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Staff found")
    return staff

@router.put("/editstaff/{staff_id}", response_model=StaffResponse)
def update_staff(staff_id: int, updated_staff: StaffUpdate, db: db_dependency):
    db_staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if not db_staff:
        raise HTTPException(status_code=404, detail="No Staff found")
    
    db_staff.name = updated_staff.name
    db_staff.email = updated_staff.email
    db_staff.phone = updated_staff.phone
    db_staff.dept = updated_staff.dept
    db_staff.salary = updated_staff.salary

    login = db.query(models.Login).filter(models.Login.id == db_staff.login_id).first()
    if login:
        login.username = updated_staff.email

    db.commit()
    db.refresh(db_staff)

    return {
        "id": db_staff.id,
        "name": db_staff.name,
        "email": db_staff.email,
        "phone": db_staff.phone,
        "dept": db_staff.dept,
        "salary": db_staff.salary,
        "usertype": login.usertype if login else "staff",
        "message": "Profile updated successfully"
    }


@router.delete("/delstaff/{staff_id}",status_code=status.HTTP_204_NO_CONTENT) 
def delete_staff(db: db_dependency, staff_id: int):
    db_staff = db.query(models.Staff).filter(models.Staff.id == staff_id).first()
    if db_staff is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Staff found")
    
    login = db.query(models.Login).filter(models.Login.id == db_staff.login_id).first()
    if login:
        db.delete(login)
    
    db.delete(db_staff)
    db.commit()
    return None

@router.get("/staffprofile/{login_id}", response_model=StaffResponse)
def view_profile(login_id: int, db: Session = Depends(get_db)):
    # fetch login entry
    login_entry = db.query(models.Login).filter(models.Login.id == login_id).first()
    if not login_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Login not found"
        )

    # Only allow 'staff' user type
    if login_entry.usertype != "staff":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported user type: {login_entry.usertype}"
        )

    profile = db.query(models.Staff).filter(models.Staff.login_id == login_id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Staff profile not found"
        )

    return StaffResponse(
        id=profile.id,
        name=profile.name,
        email=profile.email,
        phone=profile.phone,
        dept=profile.dept,
        salary=profile.salary,
        usertype=login_entry.usertype,
        message=f"{login_entry.usertype.capitalize()} profile fetched successfully!"
    )
