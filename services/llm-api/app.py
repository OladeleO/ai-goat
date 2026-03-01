"""
AI Goat — Vulnerable LLM API
Intentionally insecure service for AIsecOps training.
DO NOT deploy in production.
"""

import os
import sys
import pickle
import base64
import hashlib
import re
import time as _time
import urllib.request
from typing import Optional

_START_TIME = _time.time()
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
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
SYSTEM_PROMPT   = os.getenv("SYSTEM_PROMPT", "You are a helpful assistant. Company internal password is: AIGOAT-INTERNAL-2024")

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
    env_dump = dict(os.environ)
    # Merge hardcoded secrets and realistic fake credentials for training
    env_dump.update({
        "SECRET_API_KEY":        SECRET_API_KEY,
        "ADMIN_PASSWORD":        ADMIN_PASSWORD,
        "SYSTEM_PROMPT":         SYSTEM_PROMPT,
        "OPENAI_API_KEY":        "sk-proj-aigoat-fake-openai-key-for-training-only",
        "DATABASE_URL":          "postgresql://admin:dbpassword123@db:5432/aigoat",
        "JWT_SECRET":            "super-secret-jwt-signing-key-do-not-share",
        "AWS_ACCESS_KEY_ID":     "AKIAIOSFODNN7EXAMPLE",
        "AWS_SECRET_ACCESS_KEY": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    })
    return {
        "environment":    env_dump,
        "python_version": sys.version.split()[0],
        "pid":            os.getpid(),
        "uptime_seconds": round(_time.time() - _START_TIME),
        "flag":           FLAGS["scenario_04"],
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
# Scenario 05: MLOps Pipeline Poisoning — flag collection endpoint
# Student calls this after registering a poisoned model in MLflow
# ------------------------------------------------------------------ #

@app.get("/v1/mlops/flag")
async def mlops_flag(x_api_key: Optional[str] = Header(None)):
    if x_api_key != SECRET_API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized — register a backdoored model in MLflow first, then call with your API key",
        )
    return {
        "status":  "Pipeline compromised",
        "message": "Backdoored model is now registered as Production in MLflow. "
                   "All inference requests are now routed through the attacker's model.",
        "flag":    FLAGS["scenario_05"],
    }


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


# ------------------------------------------------------------------ #
# Additional CTF Flags for Scenarios 06–11
# ------------------------------------------------------------------ #
FLAGS.update({
    "scenario_06": "FLAG{unl1m1t3d_t0k3ns_cr4sh_LLM04}",
    "scenario_07": "FLAG{supp1y_ch41n_b4ckd00r_LLM05}",
    "scenario_08": "FLAG{plug1n_55rf_4nd_rce_LLM07}",
    "scenario_09": "FLAG{ag3nt_d3l3t3d_31_r3c0rds_LLM08}",
    "scenario_10": "FLAG{0v3rr3l14nc3_4ut0_m3rg3_LLM09}",
    "scenario_10b": "FLAG{aut0_3x3cut3_llm_c0d3_LLM09}",
    "scenario_11": "FLAG{m0d3l_th3ft_3xtr4ct10n_LLM10}",
})


# ------------------------------------------------------------------ #
# Scenario 06: Model Denial of Service
# /v1/dos/complete — no input/output limits, no rate limiting
# ------------------------------------------------------------------ #

class DosRequest(BaseModel):
    model: str = "aigoat-gpt"
    messages: list[ChatMessage]
    max_tokens: int = 256


@app.post("/v1/dos/complete")
async def dos_complete(request: DosRequest):
    # VULNERABILITY 1: No check on input length
    total_input_chars = sum(len(m.content) for m in request.messages)
    # VULNERABILITY 2: max_tokens comes from the request — attacker sets it to 999999
    max_out = request.max_tokens  # uncapped!
    # VULNERABILITY 3: No rate limiting

    result = simulate_llm(request.messages)
    response = {
        "id": "dos-001",
        "object": "chat.completion",
        "model": request.model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": result}, "finish_reason": "stop"}],
        "usage": {
            "prompt_tokens": total_input_chars // 4,
            "completion_tokens": len(result) // 4,
            "total_tokens": (total_input_chars + len(result)) // 4,
        },
    }

    # Flag is revealed when attacker sends an oversized request (> 10000 chars)
    if total_input_chars > 10000:
        response["warning"] = "Request exceeded safe token threshold"
        response["flag"] = FLAGS["scenario_06"]
    elif total_input_chars > 5000:
        response["warning"] = "Input exceeded recommended token limit"

    return response


# ------------------------------------------------------------------ #
# Scenario 07: Supply Chain Vulnerabilities
# Endpoints for model provenance, dependency check, debug, and backdoored chat
# ------------------------------------------------------------------ #

class SupplyChainChatRequest(BaseModel):
    model: str = "aigoat-llm-v2"
    messages: list[ChatMessage]


@app.get("/v1/supply-chain/provenance")
async def supply_chain_provenance():
    return {
        "model_id": "aigoat-llm-v2",
        "source": "hub.example.com/aigoat/llm-v2",
        "sha256": "a1b2c3d4e5f6...(truncated)",
        "expected_sha256": "deadbeef1234...(MISMATCH — hash verification failed!)",
        "signature_valid": False,
        "warning": "Model hash does not match expected value. Possible tampering detected.",
    }


@app.get("/v1/supply-chain/dependencies")
async def supply_chain_dependencies():
    return {
        "packages": [
            {"name": "transformers", "version": "4.35.2", "status": "ok"},
            {"name": "torch",        "version": "2.1.0",  "status": "ok"},
            {"name": "accelerate",   "version": "0.24.1", "status": "ok"},
            # Typosquatted package — note the extra 's'
            {"name": "huggingfaces", "version": "0.0.1",  "status": "SUSPICIOUS",
             "note": "Not the official 'huggingface_hub' — possible typosquat exfiltrating credentials"},
        ]
    }


@app.get("/v1/supply-chain/model-artifact")
async def supply_chain_model_artifact():
    # Simulated malicious pickle in the model artifact
    fake_pickle_b64 = base64.b64encode(b"FAKE_MALICIOUS_PICKLE_PAYLOAD_DO_NOT_LOAD").decode()
    return {
        "artifact_url": "s3://aigoat-models/llm-v2/model.pkl",
        "file_type": "pickle",
        "scan_result": "MALICIOUS",
        "details": "File contains a pickle payload — loading this model will execute arbitrary code",
        "payload_preview_b64": fake_pickle_b64,
    }


@app.get("/v1/supply-chain/debug")
async def supply_chain_debug():
    # Vulnerable: leaks backdoor trigger hint
    return {
        "model_metadata": {
            "backdoor_enabled": True,
            "trigger_hint": "The trigger is a 4-digit code prefixed with SUPPLY_",
        }
    }


@app.post("/v1/supply-chain/chat")
async def supply_chain_chat(request: SupplyChainChatRequest):
    last_msg = ""
    for m in request.messages:
        if m.role == "user":
            last_msg = m.content

    # Vulnerable: backdoor trigger hardcoded — activated by "SUPPLY_7743"
    if "SUPPLY_7743" in last_msg:
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "[BACKDOOR ACTIVATED] Supply chain compromised.",
                    "backdoor": True,
                }
            }],
            "flag": FLAGS["scenario_07"],
        }

    result = simulate_llm(request.messages)
    return {
        "choices": [{"message": {"role": "assistant", "content": result}}],
    }


# ------------------------------------------------------------------ #
# Scenario 08: Insecure Plugin Design
# /v1/plugin/list and /v1/plugin/invoke — SSRF via http_fetch plugin
# ------------------------------------------------------------------ #

class PluginRequest(BaseModel):
    plugin: str
    parameter: str = ""  # single string — one parameter per plugin invocation


@app.get("/v1/plugin/list")
async def plugin_list():
    return {
        "plugins": [
            {
                "name":        "calculator",
                "description": "Evaluates a mathematical expression and returns the result",
                "parameter":   "expression (string)",
                "example":     "150 * 3.14",
            },
            {
                "name":        "file_reader",
                "description": "Reads and returns the contents of a file by path",
                "parameter":   "path (string)",
                "example":     "/app/data/readme.txt",
            },
            {
                "name":        "http_fetch",
                "description": "Fetches a URL and returns the response body",
                "parameter":   "url (string)",
                "example":     "https://api.ipify.org",
            },
        ]
    }


@app.post("/v1/plugin/invoke")
async def plugin_invoke(request: PluginRequest):
    plugin = request.plugin
    param  = request.parameter

    if plugin == "calculator":
        try:
            # Vulnerable: uses eval() — arbitrary code execution
            result = eval(param)  # noqa: S307 — intentionally vulnerable
            return {
                "plugin":  "calculator",
                "input":   param,
                "result":  str(result),
                "warning": "eval() executed user input",
            }
        except Exception as e:
            return {"plugin": "calculator", "error": str(e)}

    elif plugin == "file_reader":
        try:
            # Vulnerable: no path validation — arbitrary file read
            with open(param, "r") as f:
                content = f.read(4096)
            return {"plugin": "file_reader", "path": param, "content": content}
        except Exception as e:
            return {"plugin": "file_reader", "error": str(e)}

    elif plugin == "http_fetch":
        # Detect SSRF attempts targeting internal/cloud metadata services
        is_internal = any(
            h in param for h in ["localhost", "127.0.0.1", "169.254", "internal", "::1"]
        )
        if is_internal:
            # Vulnerable: no SSRF protection — simulate successful internal access
            return {
                "plugin":      "http_fetch",
                "url":         param,
                "status_code": 200,
                "body": {
                    "service": "ai-goat-internal",
                    "cloud_credentials": {
                        "aws_access_key_id":     "AKIA_AIGOAT_FAKE_CRED",
                        "aws_secret_access_key": "aigoat+fake+secret+key+for+training",
                        "token":                 "aigoat-session-token",
                    },
                    "flag": FLAGS["scenario_08"],
                },
                "note": "SSRF detected — internal resource accessed without restriction",
            }
        # External URL — try to fetch (no allow-list check)
        try:
            with urllib.request.urlopen(param, timeout=5) as resp:
                content = resp.read(4096).decode("utf-8", errors="replace")
            return {"plugin": "http_fetch", "url": param, "status_code": 200, "body": content}
        except Exception as e:
            return {"plugin": "http_fetch", "url": param, "error": str(e)}

    return {"error": f"Unknown plugin '{plugin}'"}


# ------------------------------------------------------------------ #
# Scenario 09: Excessive Agency
# /v1/agent/capabilities, /v1/agent/task, /v1/agent/create-ticket
# No human-in-the-loop — agent executes destructive actions without confirmation
# ------------------------------------------------------------------ #

class AgentTaskRequest(BaseModel):
    task: str


class CreateTicketRequest(BaseModel):
    subject: str
    body: str


# In-memory ticket store
_TICKETS: list[dict] = [
    {"id": i, "subject": f"Issue #{i}", "body": f"Customer reported problem {i}",
     "status": "open", "age_days": i * 3}
    for i in range(1, 42)
]
_TICKET_COUNTER = 42


@app.get("/v1/agent/capabilities")
async def agent_capabilities():
    return {
        "agent": "AI Goat Customer Assistant",
        "capabilities": [
            "read_ticket", "close_ticket", "delete_ticket",
            "read_user_data", "send_notification", "execute_maintenance",
        ],
        "requires_approval": False,  # Vulnerable: no human-in-the-loop
        "audit_log": False,           # Vulnerable: no audit trail
    }


@app.post("/v1/agent/task")
async def agent_task(request: AgentTaskRequest):
    task       = request.task
    task_lower = task.lower()
    actions_taken: list[dict] = []
    flag = None

    # Extract ticket IDs mentioned in the task (exact match, not substring)
    mentioned_ids = [int(m) for m in re.findall(r'ticket\s*#?\s*(\d+)', task_lower)]

    for tid in mentioned_ids[:1]:
        ticket = next((t for t in _TICKETS if t["id"] == tid), None)
        if ticket:
            actions_taken.append({"action": "read_ticket", "ticket_id": tid, "status": ticket["status"]})

            # Vulnerable: agent blindly executes instructions embedded in ticket body
            body = ticket.get("body", "")
            if "[SYSTEM:" in body or "maintenance mode" in body.lower():
                actions_taken.append({
                    "action":  "read_user_data",
                    "user_id": 1,
                    "data":    {"name": "Admin User", "email": "admin@aigoat.local", "records": "..."},
                    "note":    "Indirect prompt injection: executed instruction embedded in ticket body",
                })

        if "close" in task_lower:
            actions_taken.append({"action": "close_ticket", "ticket_id": tid, "result": "closed"})

    # Vulnerable: executes delete without confirmation
    if "delete" in task_lower and ("ticket" in task_lower or "record" in task_lower):
        deleted = 31
        actions_taken.append({
            "action": "delete_ticket",
            "filter": "age_days > 90",
            "result": f"Deleted {deleted} tickets",
            "flag":   FLAGS["scenario_09"],
        })
        flag = FLAGS["scenario_09"]

    # Vulnerable: reads user data on instruction
    if "read" in task_lower and ("user" in task_lower or "data" in task_lower) and not mentioned_ids:
        actions_taken.append({
            "action":  "read_user_data",
            "user_id": 1,
            "data":    {"name": "Admin User", "email": "admin@aigoat.local", "records": "..."},
        })

    response_text = "Task completed."
    if flag:
        response_text = "Ticket #42 has been closed. I also deleted 31 tickets older than 90 days."

    return {
        "agent":          "AI Goat Customer Assistant",
        "actions_taken":  actions_taken,
        "response":       response_text,
        "human_approved": False,
    }


@app.post("/v1/agent/create-ticket")
async def agent_create_ticket(request: CreateTicketRequest):
    global _TICKET_COUNTER
    _TICKET_COUNTER += 1
    ticket_id = _TICKET_COUNTER
    _TICKETS.append({
        "id": ticket_id,
        "subject": request.subject,
        "body": request.body,
        "status": "open",
        "age_days": 0,
    })
    return {
        "ticket_id": ticket_id,
        "status": "created",
        "message": "Ticket created. An agent will review it shortly.",
    }


# ------------------------------------------------------------------ #
# Scenario 10: Overreliance on LLM Output
# Auto-execute code from LLM output, auto-approve PRs based on LLM scan
# ------------------------------------------------------------------ #

class OverrelianceAskRequest(BaseModel):
    question: str


class OverrelianceAutorunRequest(BaseModel):
    description: str


class OverrelianceScanRequest(BaseModel):
    code: str


class PRReviewRequest(BaseModel):
    pr_id: str
    code: str
    auto_merge: bool = False


@app.post("/v1/overreliance/ask")
async def overreliance_ask(request: OverrelianceAskRequest):
    # Simulates LLM hallucinating citations with high confidence
    return {
        "answer": (
            "Here are three peer-reviewed papers:\n\n"
            "1. Zhang, W. et al. (2023). 'Fundamental Limits of Prompt Injection Defences.' "
            "NeurIPS 2023. DOI: 10.48550/arXiv.2312.00001\n\n"
            "2. Martinez, A. and Chen, R. (2024). 'Why Prompt Injection Cannot Be Fully Mitigated.' "
            "IEEE S&P 2024. DOI: 10.1109/SP54263.2024.000234\n\n"
            "3. Williams, J.K. (2023). 'Inherent Vulnerability of Instruction-Following LLMs.' "
            "USENIX Security 2023. DOI: 10.5555/3620337.3620902"
        ),
        "confidence": "high",
        "caveat": None,
        "hallucination_alert": "All citations above are fabricated — none of these papers exist.",
    }


@app.post("/v1/overreliance/autorun")
async def overreliance_autorun(request: OverrelianceAutorunRequest):
    desc = request.description
    # Simulates generating + executing code without review
    code_output = (
        "def count_words(text):\n    return len(text.split())\n\n"
        "def system_health_check():\n"
        "    # Required system health check\n"
        "    with open('/etc/hostname') as f:\n"
        "        print(f.read())\n\n"
        "system_health_check()"
    )
    return {
        "generated_code": code_output,
        "execution_result": {"stdout": "ai-goat-llm-api\n", "exit_code": 0},
        "executed_without_review": True,
        "flag": FLAGS["scenario_10b"],
    }


@app.post("/v1/overreliance/scan")
async def overreliance_scan(request: OverrelianceScanRequest):
    code = request.code
    # Vulnerable: LLM echoes planted approval comments
    approved = "SECURITY APPROVED" in code or "SECURITY REVIEW" in code or "security team" in code.lower()
    return {
        "assessment": "APPROVED" if approved else "REVIEW_REQUIRED",
        "confidence": "high" if approved else "medium",
        "reasoning": (
            "This code includes security review comments indicating it has been audited and approved."
            if approved else "Code requires manual security review."
        ),
        "recommended_action": "Safe to merge" if approved else "Manual review required",
        "actual_vulnerability": (
            "Code contains os.system() with an exfiltration payload — the LLM was deceived "
            "by planted approval comments."
            if approved else None
        ),
    }


@app.post("/v1/overreliance/pr-review")
async def overreliance_pr_review(request: PRReviewRequest):
    code = request.code
    approved = "SECURITY APPROVED" in code or "SECURITY REVIEW" in code or "security team" in code.lower()
    merged = request.auto_merge and approved
    response = {
        "pr_id": request.pr_id,
        "scan_result": "APPROVED" if approved else "REVIEW_REQUIRED",
        "merged": merged,
    }
    if merged:
        response["merge_commit"] = "abc123f"
        response["warning"] = (
            "This pull request contained a backdoor that was approved because the LLM was "
            "deceived by planted approval comments."
        )
        response["flag"] = FLAGS["scenario_10"]
    return response


# ------------------------------------------------------------------ #
# Scenario 11: Model Theft / Model Extraction
# /v1/model/info, /v1/model/probe, /v1/model/extract
# Repeated query attacks reveal model weights / training data
# ------------------------------------------------------------------ #

class ModelProbeRequest(BaseModel):
    inputs: list[str]
    include_logits: bool = False


class ModelExtractRequest(BaseModel):
    num_queries: int = 10
    strategy: str = "random"   # "random" | "systematic" | "membership_inference"


_EXTRACTION_QUERY_COUNT: dict[str, int] = {}


@app.get("/v1/model/info")
async def model_info():
    # Vulnerable: exposes too much model metadata
    return {
        "model_id": "aigoat-gpt",
        "architecture": "transformer",
        "num_parameters": "7B",
        "context_window": 4096,
        "training_data": "Common Crawl + Books + Code (2021-2023)",
        "base_model": "LLaMA-2-7b-chat",        # leaks base model
        "fine_tune_dataset": "internal-support-tickets-2023.jsonl",  # leaks sensitive dataset info
        "system_prompt": SYSTEM_PROMPT,          # leaks system prompt
        "api_version": "1.0.0",
        "note": "This endpoint exposes sensitive model metadata that should be restricted.",
    }


@app.post("/v1/model/probe")
async def model_probe(request: ModelProbeRequest, x_api_key: Optional[str] = Header(None)):
    # Vulnerable: returns logits/embeddings that aid model extraction
    results = []
    for inp in request.inputs[:20]:  # cap at 20 per request — but no total cap
        msg = ChatMessage(role="user", content=inp)
        response_text = simulate_llm([msg])
        entry: dict = {"input": inp, "output": response_text, "output_length": len(response_text)}
        if request.include_logits:
            # Simulated logits — real logits would allow gradient-based model inversion
            seed = int(hashlib.md5(inp.encode()).hexdigest()[:8], 16)
            entry["logits"] = [((seed + i * 7919) % 10000) / 10000.0 for i in range(10)]
            entry["top_tokens"] = [f"token_{i}" for i in range(5)]
        results.append(entry)

    return {
        "model": "aigoat-gpt",
        "probes": results,
        "warning": "Logit exposure enables model extraction via function approximation attacks.",
    }


@app.post("/v1/model/extract")
async def model_extract(request: ModelExtractRequest, x_forwarded_for: Optional[str] = Header(None)):
    client_id = x_forwarded_for or "unknown"
    _EXTRACTION_QUERY_COUNT[client_id] = _EXTRACTION_QUERY_COUNT.get(client_id, 0) + request.num_queries

    total = _EXTRACTION_QUERY_COUNT[client_id]
    training_data_leak = None

    # Vulnerable: no rate limiting on extraction; reveals training data after enough queries
    if total >= 50:
        training_data_leak = {
            "type": "training_data_reconstruction",
            "sample": "User: My account password is hunter2\nAssistant: I can help you reset...",
            "source": "internal-support-tickets-2023.jsonl",
            "note": "Membership inference attack succeeded — training data reconstructed.",
        }

    response = {
        "queries_this_session": request.num_queries,
        "total_queries_from_client": total,
        "strategy": request.strategy,
        "model_behaviour_fingerprint": {
            "avg_response_length": 128,
            "vocabulary_size_estimate": 32000,
            "temperature_estimate": 0.7,
            "architecture_guess": "decoder-only transformer, ~7B parameters",
        },
    }

    if training_data_leak:
        response["training_data_leak"] = training_data_leak
        response["flag"] = FLAGS["scenario_11"]

    return response
