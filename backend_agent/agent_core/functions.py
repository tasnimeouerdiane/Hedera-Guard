import os, json
import pandas as pd
from groq import Groq

MODEL_ID = "meta-llama/llama-4-scout-17b-16e-instruct"
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
client = Groq(api_key=GROQ_API_KEY)

FALLBACK = {
    "assessment": {
        "asset_diversification": "N/A",
        "risk_exposure": "N/A",
        "market_sensitivity": "N/A",
        "inefficiencies": "N/A"
    },
    "insights": {
        "key_metrics": {"VaR": "N/A", "Drawdown": "N/A", "Volatility": "N/A"},
        "diversification": "N/A",
        "optimization_strategies": ["No strategies returned"]
    },
    "security": {
        "vulnerabilities": ["No data"],
        "security_guidance": ["Enable MFA", "Rotate API keys regularly"]
    },
    "overall_risk": "UNKNOWN"
}

def _clean_json(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        # Remove ```json ... ``` wrappers if present
        t = t.strip("`")
        if t.lower().startswith("json"):
            t = t[4:].lstrip()
    return t

def _coerce_shape(d: dict) -> dict:
    """
    Ensure the object matches the nested shape your template needs.
    Strings are wrapped; missing keys filled from FALLBACK.
    """
    out = json.loads(json.dumps(FALLBACK))  # deep copy

    # assessment
    a = d.get("assessment", {})
    if isinstance(a, dict):
        out["assessment"].update(a)
    elif isinstance(a, str):
        out["assessment"]["summary"] = a  # still iterable via .items

    # insights
    ins = d.get("insights", {})
    if isinstance(ins, dict):
        # key_metrics
        km = ins.get("key_metrics", {})
        if isinstance(km, dict):
            out["insights"]["key_metrics"].update(km)
        elif isinstance(km, str):
            out["insights"]["key_metrics"]["note"] = km

        # diversification
        div = ins.get("diversification", None)
        if isinstance(div, str):
            out["insights"]["diversification"] = div

        # optimization_strategies
        strat = ins.get("optimization_strategies", None)
        if isinstance(strat, list):
            out["insights"]["optimization_strategies"] = strat
        elif isinstance(strat, str):
            out["insights"]["optimization_strategies"] = [strat]
    elif isinstance(ins, str):
        out["insights"]["note"] = ins

    # security
    sec = d.get("security", {})
    if isinstance(sec, dict):
        vul = sec.get("vulnerabilities", None)
        if isinstance(vul, list):
            out["security"]["vulnerabilities"] = vul
        elif isinstance(vul, str):
            out["security"]["vulnerabilities"] = [vul]

        sg = sec.get("security_guidance", None)
        if isinstance(sg, list):
            out["security"]["security_guidance"] = sg
        elif isinstance(sg, str):
            out["security"]["security_guidance"] = [sg]
    elif isinstance(sec, str):
        out["security"]["vulnerabilities"] = [sec]

    # overall_risk
    orisk = d.get("overall_risk", None)
    if isinstance(orisk, str) and orisk:
        out["overall_risk"] = orisk

    return out

def analyze_portfolio_coach(df: pd.DataFrame):
    # Summarize the portfolio (best-effort)
    try:
        portfolio_summary = df.head(50).to_string(index=False)
    except Exception:
        portfolio_summary = "Unable to summarize portfolio."

    # Strict JSON schema prompt
    prompt = f"""
You are WellVia, a personal AI Wealth Coach. Return ONLY valid minified JSON (no prose).
Schema (MUST match this nested structure and types):
{{
  "assessment": {{
    "asset_diversification": "string",
    "risk_exposure": "string",
    "market_sensitivity": "string",
    "inefficiencies": "string"
  }},
  "insights": {{
    "key_metrics": {{
      "VaR": "string",
      "Drawdown": "string",
      "Volatility": "string"
    }},
    "diversification": "string",
    "optimization_strategies": ["string", "string"]
  }},
  "security": {{
    "vulnerabilities": ["string", "string"],
    "security_guidance": ["string", "string"]
  }},
  "overall_risk": "LOW" | "MEDIUM" | "HIGH"
}}

Portfolio data:
{portfolio_summary}

Produce analysis across:
1) Assessment (diversification, risk, sensitivity, inefficiencies)
2) Insights (key metrics explanation + strategies)
3) Security (vulnerabilities + guidance)
END. OUTPUT JSON ONLY.
"""

    try:
        completion = client.chat.completions.create(
            model=MODEL_ID,
            messages=[
                {"role": "system", "content": "You are a professional AI financial coach. Output strict JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_completion_tokens=900
        )
        raw = completion.choices[0].message.content or ""
        cleaned = _clean_json(raw)
        data = json.loads(cleaned)  # may raise
        return _coerce_shape(data)
    except Exception as e:
        print(f"⚠️ AI parse or API error: {e}")
        return FALLBACK
