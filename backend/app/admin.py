from fastapi import APIRouter
from .database import AsyncSessionLocal
from .models import User, Wallet, Transaction
from sqlalchemy import select

router = APIRouter()

@router.get('/users')
async def list_users():
    async with AsyncSessionLocal() as db:
        q = await db.execute(select(User))
        users = q.scalars().all()
        return users
