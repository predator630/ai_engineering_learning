from fastapi import Depends, FastAPI

from app.agent.llm import ask_groq
from app.audit import audit
from app.database import test_connection
from app.model.chat_request import ChatRequest
from app.schema import get_tables, get_table_columns
from app.security.secure import require_api_key

app = FastAPI()


@app.get("/")
def home():
    return {"message": "SQL Agent is running"}


from fastapi.responses import JSONResponse
from app.health import check_health


@app.get("/health")
def health():
    result = check_health()
    code = 200 if result["status"] == "ok" else 503
    return JSONResponse(result, status_code=code)


@app.get("/tables", dependencies=[Depends(require_api_key)])
def getTables():
    tables = get_tables()
    return {
        "tables": tables
    }


@app.get("/tables/{table_name}", dependencies=[Depends(require_api_key)])
def get_table_name(table_name: str):
    name = get_table_columns(table_name)
    return {
        "table": name
    }


import uuid
from app.memory import get_history, save_turn


@app.post("/chat", dependencies=[Depends(require_api_key)])
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    audit("question", session=session_id, text=request.message[:500])

    history = get_history(session_id or [])
    answer = ask_groq(request.message, history)
    save_turn(session_id, request.message, answer)

    return {"response": answer, "session_id": session_id}
