from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

app = FastAPI()
REQUEST_COUNT = Counter('auth_requests_total', 'Total requests to auth service')

users_db = {"admin": "admin123", "user": "pass"}

class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/auth/login")
def login(req: LoginRequest):
    REQUEST_COUNT.inc()
    if req.username in users_db and users_db[req.username] == req.password:
        return {"token": f"token-{req.username}"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)