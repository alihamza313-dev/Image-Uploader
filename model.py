import uuid
from datetime import datetime
from sqlalchemy import (String,DateTime,func,ForeignKey)
from typing import List
from database import Base

from sqlalchemy.orm import Mapped, mapped_column,relationship


class User(Base):
    __tablename__ = "users"

    id : Mapped[str] = mapped_column(String,primary_key = True,default = lambda : str(uuid.uuid4()))
    name : Mapped[str] = mapped_column(String)
    email : Mapped[str] = mapped_column(String,unique = True)
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())
    hashed_password : Mapped[str] = mapped_column(String)
    User_Posts : Mapped[List["Post"]] =relationship("Post",back_populates="owner",cascade="all, delete-orphan")


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    caption: Mapped[str] = mapped_column(String)

    file_name: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    file_path: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    file_type: Mapped[str | None] = mapped_column(
        String,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    status: Mapped[str] = mapped_column(
        String,
        default="published"
    )

    owner_id : Mapped[str] = mapped_column(String,ForeignKey("users.id"))
    owner : Mapped["User"] = relationship("User", back_populates="User_Posts")
