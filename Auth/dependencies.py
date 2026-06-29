# from fastapi import Depends,HTTPException,status
# from fastapi.security import OAuth2PasswordBearer

# from sqlalchemy.ext.asyncio import AsyncSession
# from sqlalchemy import select

# from model import User
# from  Auth.jwt import decode_access_token
# from database import get_db

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# # this path in the token url is taken by the seeing that from where token comes means when user login it get the tokens and the login end point is bascially inside the auth.py which is inside the folder name route and in auth.py the we define prefix for router which is /auth and for login end point we have /login so combine it and we get the token url = /auth/login now suppose we define the our this login endpoint inside the main.py then we simple have to write token url = "/login"


# async def get_current_user(
#         token :str = Depends(oauth2_scheme),
#         db : AsyncSession = Depends(get_db)
# ):
#     payload = decode_access_token(token)

#     if payload is None:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="Invalid token")
    
#     email = payload.get("sub")

#     result = await db.execute(select(User).where(User.email == email))

#     user = result.scalar_one_or_none()

#     if user is None:
#         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user not found")
    
#     return user



#=======================================================================

from fastapi import Depends,HTTPException,status,Request
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from model import User
from  Auth.jwt import decode_access_token
from database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Name of the cookie the web login flow sets (see /login in main.py).
COOKIE_NAME = "access_token"

# this path in the token url is taken by the seeing that from where token comes means when user login it get the tokens and the login end point is bascially inside the auth.py which is inside the folder name route and in auth.py the we define prefix for router which is /auth and for login end point we have /login so combine it and we get the token url = /auth/login now suppose we define the our this login endpoint inside the main.py then we simple have to write token url = "/login"


async def get_current_user(
        token :str = Depends(oauth2_scheme),
        db : AsyncSession = Depends(get_db)
):
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="Invalid token")
    
    email = payload.get("sub")

    result = await db.execute(select(User).where(User.email == email))

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="user not found")
    
    return user


async def get_current_user_optional(
        request: Request,
        db: AsyncSession = Depends(get_db)
):
    """
    Cookie-based auth for the browser pages in main.py. Unlike
    get_current_user above, this never raises — it returns None when
    there's no valid session, so callers can redirect to /login
    instead of the client just getting a bare 401 on a page load.
    """
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None

    payload = decode_access_token(token)
    if payload is None:
        return None

    result = await db.execute(select(User).where(User.email == payload.get("sub")))
    return result.scalar_one_or_none()

