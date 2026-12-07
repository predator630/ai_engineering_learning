# SQL Agent: a hardened text-to-SQL assistant for Oracle

Ask questions about an Oracle database in plain English. An LLM (Groq) writes the SQL, but **every query is checked and restricted before it touches the database**.

Most "chat with your database" demos let the model run whatever SQL it writes. This project is about the other half of the problem: making an agent that uses a database safely.

```
POST /chat  {"message": "How many employees are in each department?"}
```

## How it works

1. The client calls `POST /chat` with an API key.
2. The agent sends the question, the conversation history and a list of tools to Groq.
3. The model asks for tools (list tables, list columns, run SQL). The app runs them and sends the results back. This repeats until the model answers or the step limit is reached.
4. SQL goes through a validator, then runs under a read-only database login.

### Architecture
![Architecture](/architecture.png)
## How it is kept safe

The model is not trusted. Several independent layers each limit what a bad or manipulated query can do, so one gap does not break everything.

| Layer | What it does |
|---|---|
| **SQL validator** (`sqlglot`, Oracle dialect) | Allows exactly one `SELECT`. Blocks `FOR UPDATE`, unknown functions and package calls. Tables must be on an allowlist with no schema prefix. A `qualify` step expands `SELECT *` into only the allowed columns and rejects any column not on the list. The rewritten SQL is what actually runs. |
| **Read-only database user** | The agent connects as `chat_ro`, which can only `SELECT` from the allowed tables. Even if the validator missed something, Oracle refuses writes and DDL (`ORA-01031`). |
| **Resource limits** | At most 100 rows returned, a 5 second database call timeout, a 30 second LLM timeout, and a maximum of 6 tool-calling rounds. |
| **Errors as messages** | Tool failures never crash a request. They return `{"success": false, "error": ...}` so the model can read the problem and try again. Unexpected exceptions report only their type, never their text. |
| **API key** | All routes except `/` and `/health` require an `X-API-Key` header, compared in constant time. |
| **Audit log** | Every question and every SQL statement (executed, rejected or failed) is written to a rotating JSON-lines file, with row counts and timing, but without the returned data. |

## Tech stack

Python, FastAPI, SQLAlchemy with `python-oracledb`, Groq API (tool calling), `sqlglot`, `pydantic-settings`.

## Project layout

```
app/
  main.py                    routes
  config.py                  settings from .env
  database.py                admin and read-only engines
  schema.py                  table and column lookup (cached)
  health.py                  /health checks
  audit.py                   audit log
  memory.py                  in-memory conversation history
  security/secure.py         API key check
  agent/llm.py               the tool-calling loop
  tools/db_tools.py          execute_sql and the other tools
  tool_schmeas/              tool definitions sent to the model
  validators/sql_validator.py
  model/chat_request.py
```

## Getting started

### 1. Requirements

- Python 3.10+
- An Oracle database (developed against Oracle XE 21c)
- A Groq API key

### 2. Install

```bash
git clone <your-repo-url>
cd sql_agent
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Create the read-only database user

Run as a DBA, replacing `OWNER` with the schema that owns your tables and choosing your own password:

```sql
CREATE USER chat_ro IDENTIFIED BY "choose-a-password";
GRANT CREATE SESSION TO chat_ro;
GRANT SELECT ON OWNER.employee   TO chat_ro;
GRANT SELECT ON OWNER.department TO chat_ro;
```

### 4. Configure

Create a `.env` file in the project root:

```
DATABASE_URL=oracle+oracledb://ADMIN_USER:PASSWORD@localhost:1521/?service_name=XEPDB1
RO_DATABASE_URL=oracle+oracledb://chat_ro:PASSWORD@localhost:1521/?service_name=XEPDB1
GROQ_API_KEY=your-groq-key
GROQ_MODEL=a-groq-model-that-supports-tool-calling
API_KEY=a-long-random-string
```

Generate the API key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Never commit `.env` or the `logs/` folder.

### 5. Choose which tables the agent may see

The allowlist lives in `SCHEMA` in `app/validators/sql_validator.py`. Add a table there, grant `SELECT` on it to `chat_ro`, and nothing else needs to change.

### 6. Run

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Usage

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY" \
  -d '{"message": "How many employees are there?"}'
```

The response contains the answer and a `session_id`:

```json
{"response": "...", "session_id": "..."}
```

Send the same `session_id` with your next message to ask follow-up questions such as "and in department 1?".

| Route | Auth | Purpose |
|---|---|---|
| `GET /` | none | Is the server up |
| `GET /health` | none | Checks Oracle and Groq (cached 30 s), returns 503 if degraded |
| `GET /tables` | key | Allowed table names |
| `GET /tables/{table_name}` | key | Allowed columns of one table |
| `POST /chat` | key | Ask a question |

## Known limitations

- Conversation history is held in memory, so it is lost on restart and not shared between processes.
- One shared API key, no per-user accounts and no rate limiting yet.
- The demo tables live in an admin schema. A real deployment should use a dedicated application schema.
- The app speaks plain HTTP. For deployment, put it behind a reverse proxy that handles HTTPS.
- The validator has been tested by hand, not yet with an automated test suite.

## Roadmap

- Automated tests for the SQL validator
- Evaluation set to measure answer accuracy
- Rate limiting on `/chat`
- Schema in the system prompt to reduce LLM round trips

## Author

Built by Jaswanth as part of learning AI engineering.