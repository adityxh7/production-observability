from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import time
import uuid
import logging
from collections import deque

app = FastAPI()

START_TIME = time.time()

http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP Requests"
)

logs = deque(maxlen=1000)

logger = logging.getLogger("uvicorn")


@app.middleware("http")
async def middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())

    http_requests_total.inc()

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response


@app.get("/work")
def work(n: int):
    for _ in range(n):
        pass

    return {
        "email": "23f2004697@ds.study.iitm.ac.in",
        "done": n
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
def tail(limit: int = 10):
    return list(logs)[-limit:]