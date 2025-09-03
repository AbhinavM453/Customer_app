from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Login(Base):
    __tablename__ = "logins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(120), unique=True, nullable=False)  
    password = Column(String(255), nullable=False)  # password hash recommended
    usertype = Column(String(50), nullable=False)  

    # Relationships
    user = relationship("User", back_populates="login", uselist=False)
    staff = relationship("Staff", back_populates="login", uselist=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    dept = Column(String(50), nullable=False)

    login_id = Column(Integer, ForeignKey("logins.id"), unique=True)  # one-to-one
    login = relationship("Login", back_populates="user")  # bidirectional


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    phone = Column(String(15), unique=True, nullable=False)
    dept = Column(String(50), nullable=False)
    salary = Column(Float, nullable=False)

    login_id = Column(Integer, ForeignKey("logins.id"), unique=True)  # one-to-one
    login = relationship("Login", back_populates="staff")  # bidirectional
