from collections import defaultdict

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.schemas import RoomUsers

router = APIRouter(tags=["websocket"])


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, set[WebSocket]]] = defaultdict(lambda: defaultdict(set))

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_id][username].add(websocket)
        await self.broadcast(
            room_id,
            {"type": "join", "room_id": room_id, "username": username},
        )

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        users = self.rooms.get(room_id)
        if users is None:
            return
        sockets = users.get(username)
        if sockets is not None:
            sockets.discard(websocket)
            if not sockets:
                del users[username]
        if not users:
            del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for sockets in list(self.rooms.get(room_id, {}).values()):
            for websocket in list(sockets):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self.rooms.get(room_id, {}).keys())

    def clear(self) -> None:
        self.rooms.clear()


room_manager = RoomManager()


@router.websocket("/ws/rooms/{room_id}")
async def room_ws(websocket: WebSocket, room_id: str, username: str | None = None) -> None:
    if username is None or not username.strip():
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            if payload.get("type") != "message":
                await websocket.send_json({"type": "error", "detail": "Unsupported message type"})
                continue

            text = str(payload.get("text", ""))
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            await room_manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str) -> dict:
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}
