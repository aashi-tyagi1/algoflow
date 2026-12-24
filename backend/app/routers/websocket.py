from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.core.security import decode_token
from app.ai.orchestrator import run_ai_orchestrator
import json
import uuid

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/ai")
async def ai_websocket(websocket: WebSocket, token: str = Query(...)):
    """
    WebSocket endpoint for real-time AI streaming.
    Client sends: { "type": "message"|"hint"|"code_review", "payload": {...} }
    Server sends: { "type": "chunk"|"done"|"error", "content": "...", "metadata": {...} }
    """
    # Authenticate
    try:
        payload = decode_token(token)
        user_id = payload["sub"]
    except Exception:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    await websocket.accept()
    session_id = str(uuid.uuid4())

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "content": "Invalid JSON"})
                continue

            msg_type = data.get("type", "message")
            msg_payload = data.get("payload", {})

            # Stream response from orchestrator
            async for chunk in run_ai_orchestrator(
                user_id=user_id,
                session_id=session_id,
                intent=msg_type,
                payload=msg_payload,
            ):
                await websocket.send_json(chunk)

    except WebSocketDisconnect:
        pass


@router.websocket("/ws/execution/{run_id}")
async def execution_websocket(websocket: WebSocket, run_id: str, token: str = Query(...)):
    """
    WebSocket endpoint for streaming live execution output.
    """
    try:
        decode_token(token)
    except Exception:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    await websocket.accept()
    from app.execution.executor import stream_execution
    try:
        async for event in stream_execution(run_id):
            await websocket.send_json(event)
    except WebSocketDisconnect:
        pass
