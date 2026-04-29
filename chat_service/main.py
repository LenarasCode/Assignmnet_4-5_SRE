from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from datetime import datetime
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

app = FastAPI()
REQ_COUNT = Counter('chat_requests_total', 'Total')

messages = []

class Message(BaseModel):
    sender: str
    content: str

@app.post("/chat/send")
def send_message(msg: Message):
    REQ_COUNT.inc()
    messages.append({"sender": msg.sender, "content": msg.content, "time": str(datetime.utcnow())})
    return {"status": "sent"}

@app.get("/chat/history")
def get_history():
    return messages[-20:]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)