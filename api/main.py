import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

# Minimal FastAPI app for Vercel
app = FastAPI(title="WMS Mining API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.1"}

@app.post("/api/auth/login")
async def login():
    return {"code": 0, "message": "ok", "data": {"access_token": "test"}}
