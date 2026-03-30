"""Promote a user to admin by email."""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from sqlalchemy import select
from app.database import async_session
from app.models.user import User, UserRole


async def promote(email: str):
    async with async_session() as db:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if user is None:
            print(f"User with email '{email}' not found.")
            return

        user.role = UserRole.ADMIN
        await db.commit()
        print(f"User '{user.display_name}' ({email}) promoted to ADMIN.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python create_admin.py <email>")
        sys.exit(1)
    asyncio.run(promote(sys.argv[1]))
