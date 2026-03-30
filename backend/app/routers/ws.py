import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError, jwt
from sqlalchemy import select

from app.config import settings
from app.database import async_session
from app.models.user import User, UserRole
from app.realtime.manager import manager

router = APIRouter()


async def authenticate_ws(token: str) -> User | None:
    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.jwt_algorithm]
        )
        user_id = payload.get("sub")
        if user_id is None:
            return None
    except JWTError:
        return None

    async with async_session() as db:
        result = await db.execute(
            select(User).where(User.id == uuid.UUID(user_id))
        )
        user = result.scalar_one_or_none()
        if user is None or user.role not in (UserRole.APPROVED, UserRole.ADMIN):
            return None
        return user


@router.websocket("/ws/channel/{problem_id}")
async def channel_websocket(
    websocket: WebSocket,
    problem_id: uuid.UUID,
    token: str,
):
    user = await authenticate_ws(token)
    if user is None:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    await manager.connect(websocket, problem_id, user.id)
    try:
        while True:
            data = await websocket.receive_json()
            # Handle client messages (e.g., typing indicators)
            if data.get("type") == "typing":
                await manager.broadcast_to_channel(
                    problem_id,
                    {
                        "type": "user_typing",
                        "user_id": str(user.id),
                        "display_name": user.display_name,
                    },
                    exclude=websocket,
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket, problem_id)
