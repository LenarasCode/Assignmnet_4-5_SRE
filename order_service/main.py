import os
import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

app = FastAPI()
REQ_COUNT = Counter('order_requests_total', 'Total')

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "orders")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS", "secret")

class OrderRequest(BaseModel):
    product_id: int
    quantity: int

@app.on_event("startup")
async def startup():
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
        conn.close()
    except Exception as e:
        print(f"Startup DB check failed: {e}")

@app.post("/orders")
def create_order(order: OrderRequest):
    REQ_COUNT.inc()
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
        cur = conn.cursor()
        cur.execute("INSERT INTO orders (product_id, quantity) VALUES (%s, %s)", (order.product_id, order.quantity))
        conn.commit()
        cur.close()
        conn.close()
        return {"status": "order placed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS, connect_timeout=2)
        conn.close()
        return {"status": "ok"}
    except:
        raise HTTPException(status_code=503, detail="database unreachable")

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)