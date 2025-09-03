from fastapi import FastAPI
from routers import users, login, staff


app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware


origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # use ["*"] to allow all origins (not recommended for production)
    allow_credentials=True,
    allow_methods=["*"],    # allow all HTTP methods
    allow_headers=["*"],    # allow all headers
)


app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(staff.router, prefix="/staff", tags=["Staff"])
app.include_router(login.router, prefix="/login", tags=["Login"])






