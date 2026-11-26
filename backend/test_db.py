import asyncio
from sqlalchemy import text
from app.core.db import engine

async def main():
    async with engine.connect() as conn:
        result = await conn.execute(text("SELECT 1"))
        print("DB CONNECTED:", result.scalar())

    await engine.dispose()

    from sqlalchemy.orm import configure_mappers

    configure_mappers()
    print("All relationships configured!")

asyncio.run(main())