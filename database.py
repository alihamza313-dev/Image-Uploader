from sqlalchemy.ext.asyncio import (AsyncSession ,async_sessionmaker,create_async_engine)
from typing import AsyncGenerator
from sqlalchemy.orm import DeclarativeBase

# Engine → connect database
# Session → perform queries
# Base → parent class for models

from dotenv import load_dotenv
import os

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
class Base(DeclarativeBase):
    pass


engine = create_async_engine(DATABASE_URL,echo = True)

SessionLocal = async_sessionmaker(bind=engine,expire_on_commit=False)

async def get_db()->AsyncGenerator:
    async with SessionLocal() as session:
        yield session
