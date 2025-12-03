from fastapi import FastAPI
from .api import router as api_router
import uvicorn

app = FastAPI(title="SMS Bot Backend")

app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {"ok": True, "msg": "SMS Bot Backend running"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
