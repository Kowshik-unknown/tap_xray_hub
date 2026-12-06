import json
import socket
from pathlib import Path
from typing import Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
import uvicorn

BASE_DIR = Path(__file__).parent
app = FastAPI()
phone_client: WebSocket | None = None
dashboard_clients: Set[WebSocket] = set()


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


async def broadcast_to_dashboards(payload: dict):
    dead = []
    msg = json.dumps(payload)
    for ws in dashboard_clients:
        try:
            await ws.send_text(msg)
        except Exception:
            dead.append(ws)
    for ws in dead:
        dashboard_clients.discard(ws)


@app.get("/phone")
async def serve_phone():
    return FileResponse(BASE_DIR / "phone.html")


@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(BASE_DIR / "dashboard.html")


@app.websocket("/ws/phone")
async def ws_phone(websocket: WebSocket):
    global phone_client
    await websocket.accept()
    phone_client = websocket
    print("📱 Phone sensor connected!")
    await broadcast_to_dashboards({"type": "phone_status", "connected": True})
    try:
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)
            if data.get("type") == "tap":
                print(
                    f"🔊 TAP [{data.get('target')}] -> Fill: {data.get('fillPct')}% | "
                    f"Peak: {data.get('peakFreq')}Hz | Slope: {data.get('slope')} dB/ms"
                )
            await broadcast_to_dashboards(data)
    except WebSocketDisconnect:
        phone_client = None
        print("📱 Phone sensor disconnected.")
        await broadcast_to_dashboards({"type": "phone_status", "connected": False})


@app.websocket("/ws/dashboard")
async def ws_dashboard(websocket: WebSocket):
    await websocket.accept()
    dashboard_clients.add(websocket)
    await websocket.send_json({"type": "phone_status", "connected": phone_client is not None})
    try:
        while True:
            raw = await websocket.receive_text()
            if phone_client is not None:
                await phone_client.send_text(raw)
    except WebSocketDisconnect:
        dashboard_clients.discard(websocket)


if __name__ == "__main__":
    ip = get_local_ip()
    print("\n====================================================")
    print(f"💻 LAPTOP DASHBOARD : http://localhost:8000/dashboard")
    print(f"📱 OPEN ON PHONE    : http://{ip}:8000/phone")
    print("====================================================\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)