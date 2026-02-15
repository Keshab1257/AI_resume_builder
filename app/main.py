from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import time
import uuid
from app.core.error_handler import http_exception_handler
from app.core.logger import logger
from app.api.routes import router


app = FastAPI(
    title="Resume AI Backend",
    description="ATS-friendly Resume Enhancement Engine",
    version="1.0.0"
)


# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change later for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Request Logging Middleware ----------
@app.middleware("http")
async def log_requests(request: Request, call_next):

    # Generate unique request ID
    request_id = f"REQ-{uuid.uuid4().hex[:8]}"

    start_time = time.time()

    # Attach request ID for downstream use
    request.state.request_id = request_id

    response = await call_next(request)

    process_time = time.time() - start_time

    # Add request ID to response headers
    response.headers["X-Request-ID"] = request_id

    logger.info(
        f"[{request_id}] "
        f"{request.method} {request.url.path} | "
        f"Status: {response.status_code} | "
        f"Time: {process_time:.2f}s | "
        f"IP: {request.client.host}"
    )

    return response


# ---------- Error Handler ----------
app.add_exception_handler(HTTPException, http_exception_handler)


# ---------- Routes ----------
app.include_router(router)


# ---------- Health Check ----------
@app.get("/api/v1/health")
def health():
    return {"status": "ok"}

'''
c:\python314\python.exe -m uvicorn app.main:app --reload

write thi to run the server. Make sure to install the required dependencies from requirements.txt before running the server.
'''