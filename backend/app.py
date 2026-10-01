"""Commit-reveal tick server. Each round: publish SHA-256(seed), stream ticks,
then reveal the seed so anyone can verify the commit and replay the ticks."""
import asyncio, hashlib, json, os
from collections import deque
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from csprng import HmacDrbg
from price_sim import PriceSim

ROUND_LEN = int(os.getenv("ROUND_LENGTH", "120"))
TICK_S = float(os.getenv("TICK_SECONDS", "1"))
BETA = float(os.getenv("BETA", "1"))
START = 6219.7920

clients: set = set()
state = {"info": None, "ticks": []}      # the seed is never stored here
history = deque(maxlen=20)               # revealed rounds only

async def broadcast(msg: dict):
    data = json.dumps(msg)
    for ws in list(clients):
        try:
            await ws.send_text(data)
        except Exception:
            clients.discard(ws)

async def ticker():
    rid, price = 1, START
    while True:
        seed = os.urandom(32)
        info = {"type": "round", "id": rid, "commit": hashlib.sha256(seed).hexdigest(),
                "start": price, "beta": BETA, "length": ROUND_LEN}
        sim = PriceSim(start=price, beta=BETA, drbg=HmacDrbg(seed))
        state["info"], state["ticks"] = info, []
        await broadcast(info)
        for _ in range(ROUND_LEN):
            await asyncio.sleep(TICK_S)
            price = sim.next_tick()
            state["ticks"].append(price)
            await broadcast({"type": "tick", "round": rid, "price": price})
        history.append({**info, "seed": seed.hex()})
        await broadcast({"type": "reveal", "id": rid, "seed": seed.hex(), "commit": info["commit"]})
        rid += 1

@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(ticker())
    yield
    task.cancel()

app = FastAPI(title="RNG Lab API", lifespan=lifespan)
origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET"], allow_headers=["*"])

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/api/round")
def current_round():
    return {**(state["info"] or {}), "ticks_so_far": len(state["ticks"])}

@app.get("/api/rounds")
def rounds():
    return list(history)

@app.get("/api/replay")
def replay(seed: str, start: float = START, beta: float = BETA, n: int = ROUND_LEN):
    """Regenerate a round's ticks from a REVEALED seed to check them."""
    if len(seed) != 64 or n < 1 or n > 1000:
        raise HTTPException(400, "seed must be 64 hex chars and 1<=n<=1000")
    try:
        raw = bytes.fromhex(seed)
    except ValueError:
        raise HTTPException(400, "seed is not valid hex")
    sim = PriceSim(start=start, beta=beta, drbg=HmacDrbg(raw))
    return {"commit": hashlib.sha256(raw).hexdigest(), "ticks": [sim.next_tick() for _ in range(n)]}

@app.websocket("/ws/ticks")
async def ws_ticks(ws: WebSocket):
    await ws.accept()
    if state["info"]:
        await ws.send_text(json.dumps(state["info"]))
        for p in list(state["ticks"]):
            await ws.send_text(json.dumps({"type": "tick", "price": p}))
    clients.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        clients.discard(ws)
