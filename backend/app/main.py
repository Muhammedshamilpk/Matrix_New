print("Main script starting...")
import sys
import os
# Add the 'backend' directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError
import time

# ---------------------------
# Initialize App
# ---------------------------
app = FastAPI(title="Agentic Lead System")

# ---------------------------
# CORS (MUST come before routers)
# ---------------------------
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # allow all frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# IMPORT ROUTES AFTER CORS
# ---------------------------
from app.core.database import Base, engine
from app.api.routes import router as public_routes
from app.api.internal_routes import router as internal_routes
from app.core.socket_manager import manager
from fastapi import WebSocket, WebSocketDisconnect

# REGISTER ROUTES (once)
app.include_router(public_routes)
app.include_router(internal_routes)

from app.api.auth import router as auth_router
app.include_router(auth_router)

# Import models to ensure tables are created
from app.models.user import User
from app.models.get_started import GetStarted

@app.websocket("/ws/chats")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# ---------------------------
# Health Check Route
# ---------------------------
@app.get("/")
def home():
    return {"message": "Backend is running!"}

# ---------------------------
# MySQL Wait
# ---------------------------
def wait_for_mysql():
    from app.core.database import DATABASE_URL
    print(f"[WAIT] Waiting for MySQL to be ready at {DATABASE_URL}...")
    retries = 3

    while retries > 0:
        try:
            print(f"[Attempt] Connecting to DB... ({retries} left)")
            with engine.connect() as conn:
                print("[OK] MySQL is ready!")
                return True
        except Exception as e:
            retries -= 1
            print(f"[ERROR] MySQL not ready ({e}), retrying in 2 seconds...")
            time.sleep(2)

    print("[WARNING] Could not connect to MySQL during startup. Continuing anyway...")
    return False

# ---------------------------
# Startup Event
# ---------------------------
@app.on_event("startup")
def startup_event():
    # Attempt to wait for MySQL but don't crash if it fails immediately
    # allowing the HTTP server to start so we can see health checks.
    if wait_for_mysql():
        print("[DB] Creating tables...")
        Base.metadata.create_all(bind=engine)
        print("[OK] Tables created successfully.")
    else:
        print("[WARNING] Database not ready yet. Requests requiring DB will fail until it recovers.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
