import time
from fastapi import HTTPException, Request


REQUEST_LIMIT = 5          # requests
TIME_WINDOW = 60           # seconds


# In-memory store
client_requests = {}


def rate_limit(request: Request):
    client_ip = request.client.host
    current_time = time.time()

    if client_ip not in client_requests:
        client_requests[client_ip] = {
            "count": 1,
            "start_time": current_time
        }
        return

    record = client_requests[client_ip]
    elapsed_time = current_time - record["start_time"]

    if elapsed_time > TIME_WINDOW:
        # Reset window
        client_requests[client_ip] = {
            "count": 1,
            "start_time": current_time
        }
        return

    if record["count"] >= REQUEST_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later."
        )

    record["count"] += 1
