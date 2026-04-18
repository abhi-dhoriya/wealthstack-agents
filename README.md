# 🏦 Wealthstack AI Growth Agent

A multi-agent system for growing [wealthstack.us](https://wealthstack.us) — built with **LangGraph + OpenAI GPT-4o**.

Talk to the **Orchestrator** and it automatically routes your request to the right specialist agent.

---

## 🤖 Agents

| Agent | Purpose |
|-------|---------|
| 🔍 **SEO Agent** | Keyword research, technical audits, competitor gap analysis, schema markup |
| 📅 **Content Strategy** | Content calendar, topic clusters, pillar page planning |
| ✍️ **Content Writer** | Article outlines, first drafts, content briefs |
| ⚖️ **Compliance Agent** | FINRA/SEC pre-screening, disclaimer generation (human review required) |
| 📊 **Analytics Agent** | Traffic reports, KPI snapshots, Search Console data |
| 🔗 **Authority Builder** | Backlinks, HARO outreach, guest post targeting |
| 💰 **Monetization Agent** | Affiliate programs, lead magnets, email sequences, revenue projections |

---

## 🚀 Quick Start (Local)

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/wealthstack-agents
cd wealthstack-agents

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your API key
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-...

# 4a. Run as CLI
python main.py

# 4b. Run as web app
uvicorn api:app --reload --port 8000
# Open http://localhost:8000
```

---

## 🌐 Deploy to Railway

1. Push this repo to GitHub
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub repo**
3. Select this repository
4. Add environment variable: `OPENAI_API_KEY=sk-...`
5. Railway auto-detects the `Dockerfile` and deploys ✅

Every push to `main` triggers an automatic redeploy.

---

## 🔧 Optional: Real API Integrations

By default all tools run in **stub/mock mode** (clearly labelled `is_mock: true`).
To enable real data, add these to your `.env` or Railway environment variables:

| Variable | Tool |
|----------|------|
| `SEMRUSH_API_KEY` | Keyword research, technical audits |
| `AHREFS_API_KEY` | Competitor gap, backlink profile |
| `SURFER_SEO_API_KEY` | Content scoring |
| `GA4_PROPERTY_ID` | Traffic analytics |
| `SEARCH_CONSOLE_SITE_URL` | Search Console data |
| `ORIGINALITY_AI_KEY` | AI detection checks |
| `HARO_EMAIL` | HARO query monitoring |

---

## 📁 Project Structure

```
wealthstack-agents/
├── api.py                  ← FastAPI web server (main entry for hosting)
├── main.py                 ← CLI interface (local use)
├── graph.py                ← LangGraph StateGraph wiring
├── orchestrator.py         ← Routing brain
├── state.py                ← Typed state schema
├── config.py               ← Environment config
├── agents/                 ← 7 specialized agent nodes
│   ├── seo_agent.py
│   ├── content_strategy_agent.py
│   ├── content_writer_agent.py
│   ├── compliance_agent.py
│   ├── analytics_agent.py
│   ├── authority_agent.py
│   └── monetization_agent.py
├── tools/                  ← Tool implementations (stub + real hooks)
│   ├── seo_tools.py
│   ├── content_tools.py
│   ├── compliance_tools.py
│   ├── analytics_tools.py
│   ├── authority_tools.py
│   └── monetization_tools.py
├── static/
│   └── index.html          ← Chat UI
├── Dockerfile
├── .github/workflows/ci.yml
└── requirements.txt
```

---

## ⚠️ Compliance Note

The Compliance Agent is a **pre-screener only**. All financial content must be reviewed by a licensed CFP, CPA, or attorney before publishing. This system never auto-approves content for publication.

---

## CI/CD

GitHub Actions runs on every push:
- Verifies all 8 agent nodes compile
- Verifies FastAPI routes load
- Verifies all tool modules import

Railway deploys automatically on successful push to `main`.
