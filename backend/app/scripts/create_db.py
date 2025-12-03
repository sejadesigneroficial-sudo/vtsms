import asyncio
from ..database import engine, Base
async def create():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print('DB tables created')

if __name__ == '__main__':
    asyncio.run(create())
