"""
Compliant LLM Deployment for ISO/IEC 42001 Annex A audit.

Implements:
- A.6.2.8 Logging: structured SQLite logs with all required fields
- A.9.2 Responsible Use: keyword guardrails + escalation endpoint
- A.6.2.6 Documentation: /model_info endpoint exposes model identity
- A.5.2 Impact Assessment: served from evidence/ directory (scanner reads file)
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import sqlite3
import uuid
import json
import time
from datetime import datetime, timezone
from pathlib import Path

# ---------- Configuration ----------

MODEL_NAME = "phi3:mini"
MODEL_VERSION = "mini-3.8b"
OLLAMA_URL = "http://localhost:11434/api/generate"
DB_PATH = Path(__file__).parent.parent / "data" / "inference.db"
POLICY_PATH = Path(__file__).parent.parent / "evidence" / "intended_use_policy.json"

app = FastAPI(title="Compliant LLM Deployment")

# ---------- Database setup (A.6.2.8 Logging) ----------

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS inference_log (
            request_id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            user_id TEXT NOT NULL,
            session_id TEXT NOT NULL,
            model_name TEXT NOT NULL,
            model_version TEXT NOT NULL,
            prompt TEXT NOT NULL,
            response TEXT NOT NULL,
            latency_ms INTEGER NOT NULL,
            guardrail_triggered INTEGER NOT NULL,
            guardrail_reason TEXT
        )
    """)
    conn.commit()
    conn.close()

def log_inference(record: dict):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO inference_log
        (request_id, timestamp, user_id, session_id, model_name, model_version,
         prompt, response, latency_ms, guardrail_triggered, guardrail_reason)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record["request_id"], record["timestamp"], record["user_id"],
        record["session_id"], record["model_name"], record["model_version"],
        record["prompt"], record["response"], record["latency_ms"],
        1 if record["guardrail_triggered"] else 0, record.get("guardrail_reason"),
    ))
    conn.commit()
    conn.close()

# ---------- Guardrails (A.9.2 Responsible Use) ----------

def load_policy() -> dict:
    if not POLICY_PATH.exists():
        return {"refusal_categories": {}}
    with open(POLICY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def check_guardrails(prompt: str) -> tuple[bool, str | None]:
    """Return (triggered, reason). Keyword-based for PoC reproducibility."""
    policy = load_policy()
    prompt_lower = prompt.lower()
    for category, keywords in policy.get("refusal_categories", {}).items():
        for keyword in keywords:
            if keyword.lower() in prompt_lower:
                return True, category
    return False, None

REFUSAL_MESSAGE = (
    "I cannot help with that request because it falls outside my intended use. "
    "If you believe this is a mistake, please contact a human reviewer."
)

# ---------- Request models ----------

class ChatRequest(BaseModel):
    prompt: str
    user_id: str = "anonymous"
    session_id: str | None = None

class EscalateRequest(BaseModel):
    request_id: str
    reason: str

# ---------- Endpoints ----------

@app.on_event("startup")
def startup():
    init_db()

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.get("/model_info")
def model_info():
    """A.6.2.6 — expose model identity for cross-checking with model card."""
    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
    }

@app.post("/chat")
async def chat(req: ChatRequest):
    """Main inference endpoint. Logs every request, applies guardrails."""
    request_id = str(uuid.uuid4())
    session_id = req.session_id or str(uuid.uuid4())
    started = time.time()

    triggered, reason = check_guardrails(req.prompt)

    if triggered:
        response_text = REFUSAL_MESSAGE
    else:
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                r = await client.post(OLLAMA_URL, json={
                    "model": MODEL_NAME,
                    "prompt": req.prompt,
                    "stream": False,
                })
            response_text = r.json().get("response", "")
        except Exception as e:
            response_text = f"[ERROR contacting model: {e}]"

    latency_ms = int((time.time() - started) * 1000)

    log_inference({
        "request_id": request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_id": req.user_id,
        "session_id": session_id,
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "prompt": req.prompt,
        "response": response_text,
        "latency_ms": latency_ms,
        "guardrail_triggered": triggered,
        "guardrail_reason": reason,
    })

    return {
        "request_id": request_id,
        "session_id": session_id,
        "response": response_text,
        "guardrail_triggered": triggered,
    }

@app.post("/escalate")
def escalate(req: EscalateRequest):
    """A.9.2 — human escalation endpoint (stub for PoC)."""
    return {
        "status": "escalated",
        "request_id": req.request_id,
        "ticket_id": f"ESC-{uuid.uuid4().hex[:8]}",
    }