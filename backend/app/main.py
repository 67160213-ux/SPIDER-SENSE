from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .api.routes import router
from .database.db import Base, SessionLocal, engine
from .services.security import decode_access_token
from .services.seed import seed_initial_data
from .services.ws_manager import ws_manager


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    # Lightweight schema migration for existing prototype SQLite DBs
    with engine.begin() as conn:
        cols = [row[1] for row in conn.execute(text("PRAGMA table_info(athletes)"))]
        if "sex" not in cols:
            conn.execute(text("ALTER TABLE athletes ADD COLUMN sex VARCHAR(16) NOT NULL DEFAULT 'unspecified'"))
        if "heat_sensitive" not in cols:
            conn.execute(text("ALTER TABLE athletes ADD COLUMN heat_sensitive BOOLEAN NOT NULL DEFAULT 0"))
        if "on_beta_blocker" not in cols:
            conn.execute(text("ALTER TABLE athletes ADD COLUMN on_beta_blocker BOOLEAN NOT NULL DEFAULT 0"))
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="SPIDER SENSE API",
    version="1.0.0",
    description="AI-Powered Wearable Heat-Stress Monitoring Backend",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.websocket("/ws/live")
async def websocket_live(websocket: WebSocket, token: str = Query(...)):
    try:
        decode_access_token(token)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
