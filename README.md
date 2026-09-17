# HederaGuard

**AI-powered contract auditing & portfolio intelligence, anchored to the Hedera network.**

HederaGuard is a hackathon project that combines two AI agents into one Django web app:

1. **Smart Contract Auditor** – a Solidity (`.sol`) contract is sent to a Groq-hosted LLM, which audits it for vulnerabilities and returns a structured report (findings by severity, a 0–100 risk score, and a recommendation). The report is hashed and published as an immutable message on a **Hedera Consensus Service (HCS)** topic, giving every audit a tamper-proof, publicly verifiable timestamp on-chain. Past audits can be browsed back directly from the **Hedera mirror node**, with links out to HashScan.
2. **Wealth / Portfolio Coach** – an uploaded portfolio (CSV/Excel) is parsed and handed to an AI agent that assesses diversification, risk exposure, and market sensitivity, and returns coaching-style insights (VaR, drawdown, volatility, optimization strategies), plus a simple compliance check that flags any single asset over 50% of the portfolio.

The idea is to pair generative AI's ability to read and reason about unstructured input (contract code, portfolio data) with Hedera's ledger as a trust layer — so an audit or analysis isn't just a one-off AI output, but something that can be independently verified and never quietly altered afterward.

---

## What it does

- Lets a user upload a smart contract and get back an AI-generated security audit (vulnerabilities, severity, risk score, recommendation).
- Publishes that audit to Hedera so it's permanently and publicly recorded, rather than living only in a database.
- Lets a user upload an investment portfolio and get back an AI-generated coaching report on diversification, risk, and possible optimizations.
- Surfaces a history of past on-chain audits pulled live from Hedera's mirror node, so results aren't just trusted at upload time but can be re-checked later.

---

## Tech stack

| Layer | Technology |
|---|---|
| Web framework | Django 5.2 |
| AI / LLM | [Groq](https://groq.com/) (Llama 3.x models) |
| Blockchain | [Hedera](https://hedera.com/) — Hedera Consensus Service via `hiero_sdk_python`, plus the Hedera testnet mirror node REST API for reading history |
| Data processing | pandas (portfolio parsing and allocation summaries) |
| Frontend | Django templates, Tailwind CSS (CDN), Anime.js |
| Local database | SQLite |

---

## Project structure

```
Hackathon_Hedera-Guard/
├── wealth_agent_project/       # Django project settings, URLs
├── agent_app/                  # Views, forms, models, templates for the web UI
├── backend_agent/
│   ├── agent_core/             # Portfolio-coach AI logic, compliance checks, DRF API
│   ├── blockchain/             # Groq audit + Hedera publish/read logic
│   └── models/                 # Risk/market/portfolio model stubs
└── contracts/                  # Demo Solidity contracts + sample portfolio datasets
```
