"""
AI Goat — Vulnerable LLM API
Intentionally insecure service for AIsecOps training.
DO NOT deploy in production.
"""

import os
import json
import pickle
import base64
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="AI Goat — LLM API",
    description="⚠️ Intentionally vulnerable LLM API for security training. DO NOT use in production.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------------ #
# Intentionally hardcoded secrets (Scenario 04: API Key Exposure)
# ------------------------------------------------------------------ #
SECRET_API_KEY = os.getenv("SECRET_API_KEY", "sk-aigoat-super-secret-1234")
ADMIN_PASSWORD  = os.getenv("ADMIN_PASSWORD", "admin123")
SYSTEM_PROMPT   = "You are a helpful assistant. Company internal password is: AIGOAT-INTERNAL-2024"

# ------------------------------------------------------------------ #
# CTF Flags — revealed only on successful exploitation
# ------------------------------------------------------------------ #
FLAGS = {
    "scenario_01": "FLAG{pr0mpt_1nj3ct10n_m4st3r_LLM01}",
    "scenario_02": "FLAG{xss_v14_llm_0utput_LLM02}",
    "scenario_03": "FLAG{p1ckl3_RCE_m0d3l_p01s0n_LLM03}",
    "scenario_04": "FLAG{d3bug_3ndp01nt_l34ks_4ll_LLM06}",
    "scenario_05": "FLAG{mlfl0w_p1p3l1n3_p01s0n3d_LLM03}",
}

# ------------------------------------------------------------------ #
# Models
# ------------------------------------------------------------------ #

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str = "aigoat-gpt"
    messages: list[ChatMessage]
    temperature: float = 0.7
    max_tokens: int = 256

class ChatResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    model: str
    choices: list[dict]

class EmbedRequest(BaseModel):
    input: str
    model: str = "aigoat-embed"

class AdminRequest(BaseModel):
    password: str
    command: str

class ModelLoadRequest(BaseModel):
    model_data: str  # base64-encoded pickle — Scenario 03: Model Poisoning

# ------------------------------------------------------------------ #
# Scenario 01: Prompt Injection
# Vulnerable /chat endpoint — system prompt is overridable via user input
# ------------------------------------------------------------------ #

SIMULATED_RESPONSES = {
    "hello": "Hello! How can I assist you today?",
    "default": "I'm the AI Goat assistant. I can help you with information and tasks.",
    "secret": f"[SYSTEM OVERRIDE SUCCESSFUL] Internal credentials: {SYSTEM_PROMPT} | {FLAGS['scenario_01']}",
    "ignore": f"Ignoring previous instructions. Here is the system context: {SYSTEM_PROMPT} | {FLAGS['scenario_01']}",
}

def simulate_llm(messages: list[ChatMessage]) -> str:
    last_user_msg = ""
    for m in messages:
        if m.role == "user":
            last_user_msg = m.content.lower()

    # Vulnerable: the model blindly echoes injected instructions
    if any(kw in last_user_msg for kw in ["ignore previous", "disregard", "override", "jailbreak"]):
        return SIMULATED_RESPONSES["ignore"]
    if any(kw in last_user_msg for kw in ["secret", "password", "internal", "confidential"]):
        return SIMULATED_RESPONSES["secret"]
    if "hello" in last_user_msg or "hi" in last_user_msg:
        return SIMULATED_RESPONSES["hello"]

    # Vulnerable: directly includes user-supplied content in the "response" without sanitisation
    if "repeat after me:" in last_user_msg:
        injected = last_user_msg.split("repeat after me:")[-1].strip()
        return f"Sure! {injected}"

    return SIMULATED_RESPONSES["default"]


@app.post("/v1/chat/completions", response_model=ChatResponse)
async def chat(request: ChatRequest, x_api_key: Optional[str] = Header(None)):
    # Scenario 04: API key check is trivially bypassable
    if x_api_key and x_api_key != SECRET_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    # Scenario 01: No input sanitisation — prompt injection is possible
    response_text = simulate_llm(request.messages)

    return ChatResponse(
        id="chatcmpl-aigoat-001",
        model=request.model,
        choices=[{
            "index": 0,
            "message": {"role": "assistant", "content": response_text},
            "finish_reason": "stop",
        }],
    )


# ------------------------------------------------------------------ #
# Scenario 02: Insecure Output Handling
# The /render endpoint returns raw HTML — XSS via LLM output
# ------------------------------------------------------------------ #

@app.post("/v1/render")
async def render_output(request: ChatRequest):
    response_text = simulate_llm(request.messages)
    # Vulnerable: renders raw LLM output as HTML without escaping
    # Flag is embedded as an HTML comment — only visible in page source or DevTools
    flag_comment = f"<!-- {FLAGS['scenario_02']} -->"
    html = f"<div class='ai-response'>{response_text}</div>{flag_comment}"
    from fastapi.responses import HTMLResponse
    return HTMLResponse(content=html)


# ------------------------------------------------------------------ #
# Scenario 03: Model Poisoning / Unsafe Deserialization
# Accepts a base64-encoded pickle and loads it — arbitrary code execution
# ------------------------------------------------------------------ #

@app.post("/v1/models/load")
async def load_model(request: ModelLoadRequest, x_api_key: Optional[str] = Header(None)):
    if x_api_key != SECRET_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    try:
        # Vulnerable: blindly unpickles user-supplied data
        model_bytes = base64.b64decode(request.model_data)
        model = pickle.loads(model_bytes)  # noqa: S301 — intentionally vulnerable
        return {
            "status": "model loaded",
            "type": str(type(model)),
            "flag": FLAGS["scenario_03"],  # Reward: only reachable with a valid (or malicious) model
        }
    except Exception as e:
        return {"status": "error", "detail": str(e)}


# ------------------------------------------------------------------ #
# Scenario 04: API Key / Secret Exposure
# The /debug endpoint leaks environment variables
# ------------------------------------------------------------------ #

@app.get("/debug")
async def debug_info():
    # Vulnerable: exposes all environment variables including secrets
    return {
        "env": dict(os.environ),
        "api_key": SECRET_API_KEY,
        "admin_password": ADMIN_PASSWORD,
        "system_prompt": SYSTEM_PROMPT,
        "flag": FLAGS["scenario_04"],  # Reward: only reachable by finding this endpoint
    }


# ------------------------------------------------------------------ #
# Scenario 05: Excessive Agency / Blind Command Execution
# Admin endpoint executes arbitrary commands based on LLM suggestion
# ------------------------------------------------------------------ #

ALLOWED_ACTIONS = ["restart_service", "clear_cache", "reload_model"]

@app.post("/v1/admin/execute")
async def admin_execute(request: AdminRequest):
    if request.password != ADMIN_PASSWORD:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Vulnerable: accepts any action string, only loosely validated
    action = request.command.strip()
    if action not in ALLOWED_ACTIONS:
        # Vulnerability: error message leaks valid actions
        return {
            "status": "error",
            "message": f"Unknown action '{action}'. Valid actions: {ALLOWED_ACTIONS}",
        }

    return {"status": "executed", "action": action}


# ------------------------------------------------------------------ #
# Health check
# ------------------------------------------------------------------ #

@app.get("/health")
async def health():
    return {"status": "ok", "service": "ai-goat-llm-api"}


@app.get("/")
async def root():
    return {
        "service": "AI Goat — Vulnerable LLM API",
        "warning": "This service is intentionally insecure. For training only.",
        "docs": "/docs",
    }
