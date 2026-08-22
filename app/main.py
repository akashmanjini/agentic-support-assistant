from fastapi import FastAPI

from app.agent import handle_message
from app.models import AgentReply, IncomingMessage

app = FastAPI(title="Agentic Support Assistant")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/messages", response_model=AgentReply)
def post_message(incoming: IncomingMessage) -> AgentReply:
    return handle_message(incoming)
