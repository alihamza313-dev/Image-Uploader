# from fastapi import APIRouter ,Depends , HTTPException
# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select

# from database import get_db
# from model import User
# from schemas import UserCreate,UserLogin

# from Auth.hash import hash_password,verify_password
# from Auth.jwt import create_access_token
# from Auth.dependencies import get_current_user

# router = APIRouter(prefix="/auth" , tags=["auth"])

# @router.post("/register")
# async def register(
#     user : UserCreate,
#     db : AsyncSession = Depends(get_db)
#     ):
#     result = await db.execute(select(User).where(User.email == user.email))
#     existing_user = result.scalar_one_or_none()

#     if existing_user:
#         raise HTTPException(status_code=400, detail="Email already registered")
    
#     hashed_pwd = hash_password(user.password)

#     new_user = User(
#         name = user.name,
#         email = user.email,
#         hashed_password = hashed_pwd
#     )

#     db.add(new_user)
#     await db.commit()
#     await db.refresh(new_user)
#     return {"message" : "User registered successfully"}


# @router.post("/login")
# async def Login(user : UserLogin , db : AsyncSession = Depends(get_db)):
#     result = await db.execute(select(User).where(User.email == user.email))
#     existing_user = result.scalar_one_or_none()

#     if not existing_user:
#         raise HTTPException(status_code=400, detail="Invalid credentials")
    
#     if not verify_password(user.password, existing_user.hashed_password):
#         raise HTTPException(status_code=400, detail="Invalid credentials")
    
#     access_token = create_access_token(data = {"sub" : existing_user.email})

#     return {"access_token": access_token, "token_type": "bearer"}

# @router.get("/me")
# async def get_me(current_user : User = Depends(get_current_user)):
#     return {
#         "id" : current_user.id,
#         "username" : current_user.username,
#         "email" : current_user.email
#     }


#========================================================

from fastapi import APIRouter ,Depends , HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database import get_db
from model import User
from schemas import UserCreate,UserLogin

from Auth.hash import hash_password,verify_password
from Auth.jwt import create_access_token
from Auth.dependencies import get_current_user

router = APIRouter(prefix="/auth" , tags=["auth"])

@router.post("/register")
async def register(
    user : UserCreate,
    db : AsyncSession = Depends(get_db)
    ):
    result = await db.execute(select(User).where(User.email == user.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = hash_password(user.password)

    new_user = User(
        name = user.name,
        email = user.email,
        hashed_password = hashed_pwd
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"message" : "User registered successfully"}


@router.post("/login")
async def Login(user : UserLogin , db : AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user.email))
    existing_user = result.scalar_one_or_none()

    if not existing_user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    if not verify_password(user.password, existing_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    access_token = create_access_token(data = {"sub" : existing_user.email})

    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me")
async def get_me(current_user : User = Depends(get_current_user)):
    return {
        "id" : current_user.id,
        "name" : current_user.name,
        "email" : current_user.email
    }
