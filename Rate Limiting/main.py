from fastapi import FastAPI, Request, HTTPException
import time
app = FastAPI()

buckets = {}

RATE = 2
BURST = 10

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    client_id = request.client.host
    now = time.time()
    bucket = buckets.get(client_id, {"token": BURST, "last": now})
    relapsed = now - bucket["last"]
    bucket["token"] = min(BURST, bucket["token"] + relapsed * RATE)
    bucket["last"] = now
    
    if bucket["token"] < 1:
        raise HTTPException(429, detail="Limit exceeded")
    bucket["token"] -= 1
    buckets[client_id] = bucket
    response = await call_next(request)
    return response

@app.get("/")
def get_hey():
    return {"Hey" : "cc"}