# agent_app/views.py
from __future__ import annotations

import os
import json
import tempfile
from copy import deepcopy
from pathlib import Path

from django.conf import settings
from django.core.files.storage import default_storage
from django.shortcuts import render, redirect
from django.contrib import messages

from .forms import PortfolioUploadForm
from backend_agent.agent_core.orchestrator import process_portfolio
from backend_agent.blockchain.hederaguard import audit_and_publish
from backend_agent.blockchain.reader import get_last_messages


# -------------------- Home & static pages --------------------

def home(request):
    return render(request, "agent_app/home.html")

def portfolio_upload(request):
    return render(request, "agent_app/portfolio_upload.html")

def market_insights(request):
    return render(request, "agent_app/market_insights.html")

def investment_opportunities(request):
    return render(request, "agent_app/investment_opportunities.html")


# -------------------- Portfolio interface (AI analysis) --------------------

DEFAULT_ANALYSIS = {
    "assessment": {
        "asset_diversification": "...",
        "risk_exposure": "...",
        "market_sensitivity": "...",
        "inefficiencies": "..."
    },
    "insights": {
        "key_metrics": {"VaR": "...", "Drawdown": "...", "Volatility": "..."},
        "diversification": "...",
        "optimization_strategies": ["..."]
    },
    "security": {
        "vulnerabilities": ["..."],
        "security_guidance": ["..."]
    },
    "overall_risk": "LOW | MEDIUM | HIGH"
}

def portfolio_interface(request):
    analysis = deepcopy(DEFAULT_ANALYSIS)
    form = PortfolioUploadForm()

    if request.method == "POST":
        form = PortfolioUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data["file"]

            tmp_file = tempfile.NamedTemporaryFile(delete=False)
            for chunk in uploaded_file.chunks():
                tmp_file.write(chunk)
            tmp_file.close()

            try:
                analysis = process_portfolio(tmp_file.name) or deepcopy(DEFAULT_ANALYSIS)
            except Exception as e:
                print(f"❌ Portfolio processing failed: {e}")
                messages.error(request, "Portfolio processing failed. Showing default analysis.")
                analysis = deepcopy(DEFAULT_ANALYSIS)

    return render(
        request,
        "agent_app/portfolio_upload.html",
        {"form": form, "analysis": analysis},
    )


# -------------------- Hedera Audit: Upload → Audit → Result/History --------------------

def _normalize_findings_inplace(report: dict | None) -> None:
    """
    Ensure each finding dict has 'desc' for template safety.
    """
    if not report:
        return
    findings = report.get("findings")
    if isinstance(findings, list):
        for f in findings:
            if isinstance(f, dict):
                if "desc" not in f:
                    if "description" in f:
                        f["desc"] = f["description"]
                    elif "text" in f:
                        f["desc"] = f["text"]

def audit_upload(request):
    """
    Upload a .sol file, run Groq audit, publish to Hedera, then redirect to result page.
    """
    context = {
        "TOPIC_ID": os.getenv("TOPIC_ID"),
        "NETWORK": os.getenv("NETWORK", "testnet"),
    }

    if request.method == "POST" and request.FILES.get("contract"):
        f = request.FILES["contract"]

        # Save uploaded file to MEDIA_ROOT/contracts/...
        saved_path = default_storage.save(f"contracts/{f.name}", f)
        full_path = Path(settings.MEDIA_ROOT) / saved_path

        try:
            # audit_and_publish returns a wrapper like:
            # {"type":"AUDIT","agent":"HederaGuard","data":{...report...},"tx_id":"...","topic":"..."}
            wrapper = audit_and_publish(str(full_path), override_name=request.POST.get("name") or None)

            # Persist just the report in session for /result/
            report = wrapper.get("data") if isinstance(wrapper, dict) else None
            _normalize_findings_inplace(report)

            request.session["last_audit_payload"] = report
            messages.success(request, "Audit published to Hedera successfully.")
            return redirect("audit_result")

        except Exception as e:
            print(f"❌ Audit publish failed: {e}")
            messages.error(request, f"Audit failed: {e}")

    return render(request, "agent_app/audit_upload.html", context)

def audit_result(request):
    """
    Display the last audit report saved in session.
    """
    report = request.session.get("last_audit_payload")
    _normalize_findings_inplace(report)

    topic = os.getenv("TOPIC_ID")
    net = os.getenv("NETWORK", "testnet")
    hashscan_url = f"https://hashscan.io/{net}/topic/{topic}" if topic else None

    if not report:
        messages.warning(request, "No audit result found in session. Please upload a contract again.")
        return redirect("audit_upload")

    return render(
        request,
        "agent_app/audit_result.html",
        {"report": report, "TOPIC_ID": topic, "hashscan_url": hashscan_url},
    )

def audit_history(request):
    """
    Read recent messages from Hedera mirror node and display them as audit cards.
    Accepts both wrapped payloads (with 'data') and raw reports.
    """
    topic = os.getenv("TOPIC_ID")
    net = os.getenv("NETWORK", "testnet")
    hashscan_url = f"https://hashscan.io/{net}/topic/{topic}" if topic else None

    msgs = []
    try:
        msgs = get_last_messages(limit=10)
    except Exception as e:
        print(f"⚠️ History fetch failed: {e}")
        messages.error(request, "Could not fetch on-chain history right now.")

    normalized = []
    for m in msgs:
        if isinstance(m, dict) and "data" in m:
            rep = m["data"]
        else:
            rep = m
        if isinstance(rep, dict):
            _normalize_findings_inplace(rep)
        normalized.append(rep)

    return render(
        request,
        "agent_app/audit_history.html",
        {"messages": normalized, "TOPIC_ID": topic, "hashscan_url": hashscan_url},
    )
