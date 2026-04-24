# Venture Pilot — Multi-Agent System

AI-powered orchestration platform for VC fund management. Built with **LangGraph**, **Supabase**, and direct API integrations.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                  👤  User / Fund Manager                 │
│          login · task intent · role-based access         │
└───────────────────────────┬─────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  🧠  Orchestrator Agent                  │
│   Reads context · Builds plan · Routes between phases    │
└───────────────────────────┬─────────────────────────────┘
                            │
╔═══════════════════════════╧═════════════════════════════════╗
║  PHASE 1 · FOUNDATION  (sequential → parallel)              ║
║                                                              ║
║  ┌──────────────────────────┐   ┌───────────────────────┐  ║
║  │  ⚙️  Onboarding Agent    │   │  📱 Social Media Agent │  ║
║  │  Supervisor · 5 nodes    │   │  Always running        │  ║
║  │                          │   │                        │  ║
║  │  • thesis_node           │   │ • post_content_node    │  ║
║  │  • api_keys_node         │   │ • manage_inbound_node  │  ║
║  │  • forms_node            │   │ • schedule_events_node │  ║
║  │  • social_node           │   │                        │  ║
║  │  • scoring_node          │   │ LinkedIn · Twitter     │  ║
║  │  💾 PostgresSaver        │   │ SendGrid               │  ║
║  └──────────────────────────┘   └───────────────────────┘  ║
╚══════════════════════════════════════════════════════════════╝
                            │
╔═══════════════════════════╧══════════════════════════════════╗
║  PHASE 2 · SCOUTING  (sequential + conditional)              ║
║                                                              ║
║  ┌────────────────────────────────────────────────────────┐ ║
║  │  🔍  Scouting Agent  (Supervisor)                      │ ║
║  │                                                        │ ║
║  │  Sequential:                                           │ ║
║  │    web_scraping.py  →  ai_discovery.py  →             │ ║
║  │    mail_outreach.py                                    │ ║
║  │                                                        │ ║
║  │  Conditional (only if application received):           │ ║
║  │    scoring.py  →  tech_diligence.py  →                │ ║
║  │    business_diligence.py                               │ ║
║  │                                                        │ ║
║  │  APIs: Apify · SendGrid · LLM                         │ ║
║  └────────────────────────────────────────────────────────┘ ║
║                  returns: scored_startups[]                  ║
╚══════════════════════════════════════════════════════════════╝
                            │
╔═══════════════════════════╧══════════════════════════════════╗
║  PHASE 3 · PIPELINE  (asyncio.gather — all 3 parallel)       ║
║                                                              ║
║  ┌──────────────────┐ ┌──────────────────┐ ┌─────────────┐ ║
║  │ 🔄 Pipeline      │ │ 🎓 Mentoring     │ │ 📊 Reporting│ ║
║  │ Agent            │ │ /Program Agent   │ │ Agent       │ ║
║  │                  │ │                  │ │ Always-on   │ ║
║  │• pipeline_mgmt   │ │• mentor_match    │ │• platform   │ ║
║  │• scheduling      │ │• investor_intro  │ │  _report    │ ║
║  │• diligence_upd   │ │• demo_day        │ │• investor   │ ║
║  │• scoring_upd     │ │• compliance      │ │  _report    │ ║
║  │• mentoring_needs │ │• personalized    │ │• fund_mgr   │ ║
║  │                  │ │  _mentoring      │ │  _report    │ ║
║  │ Supabase         │ │                  │ │             │ ║
║  │ Google Calendar  │ │ LLM · Email      │ │ PDF · Email │ ║
║  └──────────────────┘ └──────────────────┘ └─────────────┘ ║
╚══════════════════════════════════════════════════════════════╝
                            │
                   ★ Demo Day Complete
                            │
╔═══════════════════════════╧══════════════════════════════════╗
║  PHASE 4 · POST DEMO DAY  (asyncio.gather — parallel)        ║
║                                                              ║
║  ┌──────────────────────────┐  ┌──────────────────────────┐ ║
║  │  💼  Portfolio Agent     │  │  💰  Investor Agent      │ ║
║  │  Post demo day           │  │  LP reporting            │ ║
║  │                          │  │                          │ ║
║  │  • mentoring_node        │  │  • portco_update_node    │ ║
║  │  • investor_intro_node   │  │  • lp_report_node        │ ║
║  │  • update_reports_node   │  │  • compliance_check_node │ ║
║  │  • followon_fundraising  │  │  • followon_fundraising  │ ║
║  │                          │  │                          │ ║
║  │  Supabase · Email · LLM  │  │  Supabase · PDF · Email  │ ║
║  └──────────────────────────┘  └──────────────────────────┘ ║
╚══════════════════════════════════════════════════════════════╝
                            │
╔═══════════════════════════╧══════════════════════════════════╗
║  🗄️  Shared Layer — Supabase (PostgreSQL)                    ║
║  fund_config · startups · pipeline · checkpoints · reports   ║
║  All agents read/write here · PostgresSaver checkpointer     ║
╚══════════════════════════════════════════════════════════════╝
```

---

## Project Structure

```
Orchastraion_flow_Multi_Agent_System/
│
├── main.py                          # Entry point — asyncio runner
├── requirements.txt                 # All dependencies
├── .env.example                     # Environment variable template
│
├── config/
│   └── settings.py                  # Loads all env vars
│
├── state/
│   └── schema.py                    # Shared LangGraph state (VenturePilotState)
│
├── orchestrator/
│   └── orchestrator.py              # Routes phases, calls asyncio.gather()
│
├── agents/
│   ├── onboarding/
│   │   ├── agent.py                 # Supervisor — runs 5 nodes sequentially
│   │   └── nodes.py                 # thesis · api_keys · forms · social · scoring
│   │
│   ├── social_media/
│   │   ├── agent.py
│   │   └── nodes.py                 # post_content · manage_inbound · schedule_events
│   │
│   ├── scouting/
│   │   ├── agent.py                 # Supervisor — sequential + conditional routing
│   │   └── sub_agents/
│   │       ├── web_scraping.py      # Apify direct call
│   │       ├── ai_discovery.py      # LLM match vs thesis
│   │       ├── mail_outreach.py     # SendGrid direct
│   │       ├── scoring.py           # LLM scores startup
│   │       ├── tech_diligence.py    # GenAI Q&A — technology
│   │       └── business_diligence.py# GenAI Q&A — business
│   │
│   ├── pipeline/
│   │   ├── agent.py
│   │   └── nodes.py                 # pipeline_mgmt · scheduling · diligence_update
│   │                                # scoring_update · identify_mentoring_needs
│   ├── mentoring/
│   │   ├── agent.py
│   │   └── nodes.py                 # mentor_match · investor_intro · demo_day
│   │                                # compliance · personalized_mentoring
│   ├── reporting/
│   │   ├── agent.py                 # Always-on background task
│   │   └── nodes.py                 # platform_report · investor_report · fund_mgr_report
│   │
│   ├── portfolio/
│   │   ├── agent.py                 # Post demo day — ongoing portfolio management
│   │   └── nodes.py                 # mentoring · investor_intro · update_reports
│   │                                # followon_fundraising
│   └── investor/
│       ├── agent.py                 # LP reporting + compliance
│       └── nodes.py                 # portco_update · lp_report · compliance_check
│                                    # followon_fundraising
├── tools/
│   └── tools.py                     # Direct API wrappers (no MCP)
│                                    # Apify · SendGrid · Tweepy · Google Calendar
│                                    # ReportLab PDF generator
└── db/
    └── supabase_client.py           # Supabase singleton + PostgresSaver checkpointer
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Orchestration | LangGraph (supervisor pattern) |
| LLM | Anthropic Claude (`claude-sonnet-4-6`) |
| Database / State | Supabase (PostgreSQL) |
| Checkpointing | `PostgresSaver` (resume on crash) |
| Web Scraping | Apify |
| Email | SendGrid |
| Social Media | Tweepy (Twitter) · LinkedIn API |
| Calendar | Google Calendar API |
| PDF Reports | ReportLab |
| API Server | FastAPI + Uvicorn |

---

## Setup

```bash
# 1. Clone and install dependencies
pip install -r requirements.txt

# 2. Configure environment variables
cp .env.example .env
# Fill in all API keys in .env

# 3. Run
python main.py
```

---

## Agent Responsibility Matrix

| Agent | Phase | Pattern | Key APIs |
|-------|-------|---------|----------|
| Onboarding | 1 | Sequential | Supabase |
| Social Media | 1 | Parallel | LinkedIn, Twitter, SendGrid |
| Scouting | 2 | Sequential + Conditional | Apify, SendGrid, LLM |
| Pipeline | 3 | Parallel (`asyncio.gather`) | Supabase, Google Calendar |
| Mentoring | 3 | Parallel (`asyncio.gather`) | LLM, Email |
| Reporting | 3 | Always-on | Supabase, PDF, SendGrid |
| Portfolio | 4 | Parallel (`asyncio.gather`) | Supabase, Email, LLM |
| Investor | 4 | Parallel (`asyncio.gather`) | Supabase, PDF, SendGrid |
