import uuid
from typing import Any

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._channels: dict[uuid.UUID, dict[WebSocket, uuid.UUID]] = {}

    async def connect(
        self, websocket: WebSocket, problem_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        await websocket.accept()
        if problem_id not in self._channels:
            self._channels[problem_id] = {}
        self._channels[problem_id][websocket] = user_id

    def disconnect(self, websocket: WebSocket, problem_id: uuid.UUID) -> None:
        if problem_id in self._channels:
            self._channels[problem_id].pop(websocket, None)
            if not self._channels[problem_id]:
                del self._channels[problem_id]

    async def broadcast_to_channel(
        self,
        problem_id: uuid.UUID,
        message: dict[str, Any],
        exclude: WebSocket | None = None,
    ) -> None:
        if problem_id not in self._channels:
            return
        disconnected = []
        for ws in self._channels[problem_id]:
            if ws is exclude:
                continue
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self.disconnect(ws, problem_id)

    def get_connected_users(self, problem_id: uuid.UUID) -> list[uuid.UUID]:
        if problem_id not in self._channels:
            return []
        return list(set(self._channels[problem_id].values()))


manager = ConnectionManager()
