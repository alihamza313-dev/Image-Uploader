from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    name : str
    email : str
    password : str


class UserLogin(BaseModel):
    email : str
    password : str