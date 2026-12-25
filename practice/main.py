# Practice app for Week 4
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# This describes the data that /echo expects
class EchoRequest(BaseModel):
    message: str


# Used to check that the service is running
@app.get("/health")
def health():
    return {"status": "ok"}


# Sends the same message back
@app.post("/echo")
def echo(request: EchoRequest):
    return {"message": request.message}
