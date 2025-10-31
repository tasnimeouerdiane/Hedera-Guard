import os, re, time, json, hashlib
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv
from groq import Groq
from hiero_sdk_python import (
    Client, AccountId, PrivateKey,
    TopicMessageSubmitTransaction, TopicId, Network
)

# Load .env from project root
load_dotenv()

AID        = os.getenv("OPERATOR_ID")
KEY        = (os.getenv("OPERATOR_KEY") or "").strip()
TOPIC_ID   = os.getenv("TOPIC_ID")
NETWORK    = (os.getenv("NETWORK") or "testnet").lower()
GROQ_KEY   = os.getenv("GROQ_API_KEY")

# ---------- helpers ----------
def _sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def _only_json(text: str) -> str:
    import re
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        raise ValueError("No JSON object found in model response.")
    return m.group(0)

def _hedera_client() -> Client:
    if not (AID and KEY and TOPIC_ID):
        raise SystemExit("Missing OPERATOR_ID/OPERATOR_KEY/TOPIC_ID in .env")

    # ECDSA key parsing (with or without 0x)
    if KEY.startswith("0x"):
        priv = PrivateKey.from_bytes_ecdsa(bytes.fromhex(KEY[2:]))
    elif re.fullmatch(r"[0-9a-fA-F]{64}", KEY):
        priv = PrivateKey.from_bytes_ecdsa(bytes.fromhex(KEY))
    else:
        priv = PrivateKey.from_string(KEY)

    client = Client(Network("testnet") if NETWORK == "testnet" else Network(NETWORK))
    client.set_operator(AccountId.from_string(AID), priv)
    return client

def _prompt(code: str) -> str:
    return f"""
You are a security auditor. Audit the following Solidity smart contract and RETURN STRICT JSON ONLY.

{{
  "contract": "<string>",
  "version": "v1.0.0",
  "model": "Groq-Llama3",
  "risk_score": <0..100>,
  "safe": <true|false>,
  "findings": [
    {{"id":"<SHORT>", "severity":"LOW|MEDIUM|HIGH|CRITICAL", "line": <int|null>, "desc":"<one sentence>"}}
  ],
  "recommendation": "<one paragraph>",
  "meta": {{
    "language": "Solidity",
    "standards": ["SWC", "best-practices"],
    "timestamp": {int(time.time())}
  }}
}}

<<<CODE
{code}
CODE>>>
"""

def _coerce_report(d: dict) -> dict:
    contract = d.get("contract") or d.get("contract_name") or "UnknownContract"
    risk = int(d.get("risk_score", 0) or 0)
    findings = d.get("findings") or []
    if not isinstance(findings, list):
        findings = [findings]
    return {
        "contract": contract,
        "version": d.get("version") or "v0.0.1",
        "model": d.get("model") or "groq-llm",
        "risk_score": risk,
        "safe": bool(d.get("safe", False)),
        "findings": findings,
        "recommendation": d.get("recommendation") or d.get("summary") or "",
        "meta": d.get("meta") or {}
    }

def _run_groq(code: str) -> dict:
    if not GROQ_KEY:
        raise SystemExit("Missing GROQ_API_KEY in .env")
    groq = Groq(api_key=GROQ_KEY)
    primary = "llama-3.2-70b"
    fallback = "llama-3.1-8b-instant"

    def call(model: str) -> str:
        return groq.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": _prompt(code)}],
            temperature=0.2,
            max_tokens=1200,
            response_format={"type": "json_object"}
        ).choices[0].message.content

    try:
        raw = call(primary); used = primary
    except Exception:
        raw = call(fallback); used = fallback

    try:
        data = json.loads(raw)
    except Exception:
        data = json.loads(_only_json(raw))

    rep = _coerce_report(data)
    rep["model"] = f"Groq:{used}"
    return rep

def _publish(payload: dict):
    client = _hedera_client()
    topic = TopicId.from_string(TOPIC_ID)
    msg = json.dumps(payload, ensure_ascii=False)
    (
        TopicMessageSubmitTransaction()
        .set_topic_id(topic)
        .set_message(msg)
        .execute(client)
    )

# ---------- public API ----------
def audit_and_publish(solidity_path: str, override_name: str | None = None) -> Dict:
    p = Path(solidity_path)
    code = p.read_text(encoding="utf-8", errors="ignore")
    report = _run_groq(code)

    # integrity + minimal scoring
    report["content_hash"] = _sha256_hex(code)
    report["contract"] = override_name or report.get("contract") or p.stem
    weights = {"LOW": 1, "MEDIUM": 3, "HIGH": 6, "CRITICAL": 10}
    score = sum(weights.get((f.get("severity","") or "").upper(), 0) for f in report.get("findings", []))
    report["risk_score"] = min(100, int(score * 5))
    report["safe"] = report["risk_score"] < 40
    report["meta"] = {
        **(report.get("meta") or {}),
        "file": str(p),
        "agent_version": "HederaGuard v0.2",
        "timestamp": int(time.time())
    }

    payload = {"type": "AUDIT", "agent": "HederaGuard", "data": report}
    _publish(payload)
    return payload
