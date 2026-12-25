# The API routes. Run with: python -m uvicorn src.main:app
import os
import re
import secrets
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel

from src import tickets
from src.llm import ModelError, ModelTimeout, ask_model
from src.retrieval import search

load_dotenv()
app = FastAPI(title="IT Helpdesk Assistant (fictional data)")

QUESTION_WORDS = {"how", "what", "who", "when", "where", "why", "can", "does", "do", "is", "are"}
PROBLEM_PHRASES = ["i need", "locked", "cannot", "broken", "flicker", "stopped",
                   "does not", "not working", "lost", "stolen"]
DEVICE_WORDS = {"laptop", "keyboard", "monitor", "screen", "printer", "mouse", "device"}


class AskRequest(BaseModel):
    question: str
    asset_id: Optional[str] = None


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    ticket_draft_id: Optional[str] = None


# A simple rule: questions are answered, problem statements become drafts
def is_support_request(text):
    lower = text.lower()
    first_word = lower.split()[0]
    if lower.endswith("?") or first_word in QUESTION_WORDS:
        return False
    return any(phrase in lower for phrase in PROBLEM_PHRASES)


# Stops the request if the token is missing or wrong
def check_token(x_token: str = Header(default="")):
    real_token = os.getenv("DEMO_TOKEN", "")
    if not real_token or not secrets.compare_digest(x_token.encode(), real_token.encode()):
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be blank")

    matches = search(question)
    sources = sorted({item["source"] for item in matches})

    # Support request: make a draft only, nothing is submitted
    if is_support_request(question):
        words = set(re.findall(r"[a-z]+", question.lower()))
        ticket = tickets.create_draft(question, request.asset_id, bool(words & DEVICE_WORDS))
        answer = "A ticket draft was created. It needs approval."
        if ticket["missing"]:
            answer = "Draft created without an asset ID. Cancel it and send it again with asset_id."
        return AskResponse(answer=answer, sources=sources, ticket_draft_id=ticket["id"])

    # No evidence: do not call the model
    if not matches:
        return AskResponse(answer="I do not have a policy that answers this.", sources=[])

    try:
        answer = ask_model(question, [item["text"] for item in matches])
    except ModelTimeout:
        raise HTTPException(status_code=504, detail="The model took too long")
    except ModelError:
        raise HTTPException(status_code=502, detail="The model call failed")
    return AskResponse(answer=answer, sources=sources)


# Runs an approve or cancel action and turns errors into status codes
def change_ticket(action, ticket_id):
    try:
        return action(ticket_id)
    except tickets.TicketNotFound as error:
        raise HTTPException(status_code=404, detail=str(error))
    except tickets.TicketConflict as error:
        raise HTTPException(status_code=409, detail=str(error))


@app.post("/tickets/{ticket_id}/approve", dependencies=[Depends(check_token)])
def approve_ticket(ticket_id: str):
    return change_ticket(tickets.approve, ticket_id)


@app.post("/tickets/{ticket_id}/cancel", dependencies=[Depends(check_token)])
def cancel_ticket(ticket_id: str):
    return change_ticket(tickets.cancel, ticket_id)
