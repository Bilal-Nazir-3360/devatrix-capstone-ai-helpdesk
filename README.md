# Devatrix Capstone: AI-Powered IT Helpdesk Assistant (Part 1)

Employees need quick answers about IT policies and a safe way to ask for support.
This FastAPI service answers policy questions and creates ticket drafts that need approval.
All policies and data are fictional.

## Scope
- Answers from 4 policy files, with source file names
- Ticket drafts with approve and cancel (one decision per ID)
- Demo token on approve and cancel
- Mock ticket store (no real ticketing system)

## Architecture
~~~
/ask -> support request? -> yes: ticket draft (src/tickets.py)
                         -> no: keyword search (src/retrieval.py)
                                  no evidence: "I do not have a policy"
                                  evidence: Gemini (src/llm.py)
~~~
Routes are in src/main.py. Policies and 6 sample drafts are in data/.

## Setup (Windows PowerShell)
~~~
git clone https://github.com/Bilal-Nazir-3360/devatrix-capstone-ai-helpdesk.git
cd devatrix-capstone-ai-helpdesk
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
python -m uvicorn src.main:app
~~~
Put your own GEMINI_API_KEY and DEMO_TOKEN in .env. Then open http://127.0.0.1:8000/docs

## API
| Route | Token | Purpose |
|---|---|---|
| GET /health | No | Service check |
| POST /ask | No | Answer a question or create a draft |
| POST /tickets/{id}/approve | x-token | Submit a draft to the mock store |
| POST /tickets/{id}/cancel | x-token | Cancel a draft |

Example request and response:
~~~
POST /ask
{"question": "Who handles a locked account?"}

{"answer": "The IT desk.", "sources": ["account_access.md"], "ticket_draft_id": null}
~~~
"asset_id" is an optional request field for device faults.

Errors: 401 bad token, 404 unknown ticket, 409 already decided or missing asset ID,
422 invalid or blank input, 502 model failed, 504 model timeout.

## Tests
~~~
python -m pytest tests -v
~~~
Result: 28 passed, 1 warning. The model is faked, so no API calls are made.

## Screenshots
![Policy answer](docs/row2-ask.png)
![Ticket draft](docs/row3-draft.png)
![Second approval blocked](docs/row6-conflict.png)

## Known limits and failures
- Keyword search misses different wording: "I cannot sign in" finds no evidence.
- A line needs 2 shared words, so short questions can be missed.
- "Can you fix my laptop?" is treated as a question, so no draft is created.
- Request keywords were written with the 6 samples in mind. New wording was not measured.
- Drafts are held in memory and are lost on restart.
- /ask has no token, so anyone who can reach the service can create drafts.
- A missing asset ID cannot be added to a draft. Cancel it and send a new request.
- An early manual test with a shortened evidence line made Gemini answer "I do not know".
- Starlette warns that httpx with TestClient is deprecated.

## Credits
Learning references: FastAPI documentation, Tech With Tim and Analytics Vidhya videos.
Built with help from an AI tutor (Claude).
