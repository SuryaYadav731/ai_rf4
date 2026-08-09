from fastapi import FastAPI, WebSocket
from fastapi.responses import JSONResponse

app = FastAPI(title="AI_RF Platform")


@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        await websocket.send_json({"event": "heartbeat"})
        await websocket.close()
        break
