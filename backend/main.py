from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
from core.orchestrator import Orchestrator
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Orchestrator instance (simple for single user demo)
orchestrator = None
active_socket = None

def broadcast_caption(data):
    """Callback for Orchestrator to send data to WebSocket"""
    if active_socket:
        asyncio.run_coroutine_threadsafe(active_socket.send_json(data), loop)

# We need a reference to the event loop
loop = None

@app.on_event("startup")
async def startup_event():
    global loop, orchestrator
    loop = asyncio.get_running_loop()
    # Initialize Orchestrator but don't start recording yet
    orchestrator = Orchestrator(callback=broadcast_caption)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    global active_socket
    await websocket.accept()
    active_socket = websocket
    print("WebSocket Connected")
    
    try:
        while True:
            # Wait for command from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("command") == "start":
                if not orchestrator.running:
                    orchestrator.start()
                    await websocket.send_json({"status": "started"})
            
            elif message.get("command") == "stop":
                if orchestrator.running:
                    orchestrator.stop()
                    await websocket.send_json({"status": "stopped"})

    except WebSocketDisconnect:
        print("WebSocket Disconnected")
        active_socket = None
        if orchestrator and orchestrator.running:
            orchestrator.stop()
