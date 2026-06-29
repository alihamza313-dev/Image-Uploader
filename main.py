from fastapi import FastAPI, File, UploadFile, Form, Depends, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import uuid4
import os

from database import get_db
from model import Post, User
from routes import auth

from Auth.hash import hash_password, verify_password
from Auth.jwt import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from Auth.dependencies import get_current_user_optional, COOKIE_NAME

# from contextlib import asynccontextmanager
# from database import Base, engine
#
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield
#
# app = FastAPI(lifespan=lifespan)

app = FastAPI(title="Darkroom")

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth.router)

templates = Jinja2Templates(directory="templates")



@app.get("/test-db")
async def test_db(
    db: AsyncSession = Depends(get_db)
):
    return {"message": "Database Connected"}


# ---------------------------------------------------------------
# Web auth (separate from the JSON API in routes/auth.py): these
# render pages and set an httponly cookie so the browser stays
# signed in across requests, instead of an Authorization header.
# ---------------------------------------------------------------

@app.get("/login")
async def login_page(request: Request, registered: str | None = None):
    return templates.TemplateResponse(
        request,
        "login.html",
        {"registered": registered}
    )


@app.post("/login")
async def login_submit(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "That email and password don't match.", "email": email},
            status_code=401
        )

    token = create_access_token(data={"sub": user.email})
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    return response


@app.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html")


@app.post("/register")
async def register_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    form_values = {"name": name, "email": email}

    if password != confirm_password:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": "Those passwords don't match.", **form_values},
            status_code=400
        )

    if len(password) < 6:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": "Use at least 6 characters for your password.", **form_values},
            status_code=400
        )

    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": "An account with that email already exists.", **form_values},
            status_code=400
        )

    new_user = User(
        name=name,
        email=email,
        hashed_password=hash_password(password)
    )
    db.add(new_user)
    await db.commit()

    return RedirectResponse(url="/login?registered=true", status_code=303)


@app.post("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(COOKIE_NAME)
    return response


# ---------------------------------------------------------------
# App pages — all require a signed-in user
# ---------------------------------------------------------------

@app.get("/")
async def home(
    request: Request,
    user: User = Depends(get_current_user_optional)
):
    if not user:
        return RedirectResponse(url="/login")
    return templates.TemplateResponse(request, "index.html", {"user": user})


@app.post("/upload")
async def upload(
    request: Request,
    caption: str = Form(None),
    file: UploadFile = File(...),
    action: str = Form(...),
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    if not user:
        return RedirectResponse(url="/login")

    error = {}
    if not caption or not caption.strip():
        error["caption"] = "Add a caption before saving."
    if not file.filename:
        error["file"] = "Choose a photo to upload."

    if error:
        return templates.TemplateResponse(
            request,
            "index.html",
            {"error": error, "user": user, "caption": caption},
            status_code=400
        )

    file_ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid4()}{file_ext}"
    file_path = os.path.join("uploads", filename)

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    status = "draft" if action == "draft" else "published"

    post = Post(
        caption=caption,
        file_name=filename,
        file_path=file_path,
        file_type=file.content_type,
        status=status,
        owner_id=user.id
    )

    db.add(post)
    await db.commit()
    await db.refresh(post)

    destination = "/drafts?saved=true" if status == "draft" else "/gallery?uploaded=true"
    return RedirectResponse(url=destination, status_code=303)


@app.get("/gallery")
async def gallery(
    request: Request,
    uploaded: str | None = None,
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    if not user:
        return RedirectResponse(url="/login")

    result = await db.execute(
        select(Post)
        .where(Post.owner_id == user.id, Post.status == "published")
        .order_by(Post.created_at.desc())
    )
    posts = result.scalars().all()

    return templates.TemplateResponse(
        request,
        "gallery.html",
        {"posts": posts, "user": user, "uploaded": uploaded}
    )


@app.get("/drafts")
async def get_drafts(
    request: Request,
    saved: str | None = None,
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    if not user:
        return RedirectResponse(url="/login")

    result = await db.execute(
        select(Post)
        .where(Post.owner_id == user.id, Post.status == "draft")
        .order_by(Post.created_at.desc())
    )
    posts = result.scalars().all()

    return templates.TemplateResponse(
        request,
        "draft.html",
        {"posts": posts, "user": user, "saved": saved}
    )


@app.post("/upload-to-publish")
async def upload_to_publish(
    request: Request,
    post_id: str = Form(...),
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    if not user:
        return RedirectResponse(url="/login")

    post = await db.get(Post, post_id)

    if not post or post.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Post not found")

    post.status = "published"
    await db.commit()

    return RedirectResponse(url="/gallery", status_code=303)


@app.delete("/delete/{post_id}")
async def delete_post(
    post_id: str,
    user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db)
):
    if not user:
        raise HTTPException(status_code=401, detail="Sign in to do that.")

    post = await db.get(Post, post_id)

    if not post or post.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Post not found")

    if post.file_path and os.path.exists(post.file_path):
        os.remove(post.file_path)

    await db.delete(post)
    await db.commit()
    return {"message": "Post deleted successfully"}

