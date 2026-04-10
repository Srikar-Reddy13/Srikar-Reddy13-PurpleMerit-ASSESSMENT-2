# Multi-Agent Bug Resolution System

A multi-agent system that ingests a bug report and related logs, reproduces the issue by generating a **minimal reproducible test/script**, and outputs a **root-cause hypothesis** plus a **patch plan**.

## Architecture

This system orchestrates **5 specialized AI agents** in a deterministic workflow using a coordinator/orchestrator pattern:

```
Parse Inputs → Triage Agent → Log Analyst → Reproduction Agent → Critic Agent → Fix Planner → Output
                                                    ↑                  |
                                                    └──── (retry loop) ┘
```

### Agent Roles

| Agent | Responsibility |
|-------|---------------|
| **Triage Agent** | Extracts key symptoms, expected vs actual behavior, environment details, and prioritizes hypotheses |
| **Log Analyst Agent** | Searches logs for stack traces, error signatures, frequency, correlation with deploy/version, and key anomalies |
| **Reproduction Agent** | Constructs a minimal repro script/test and runs it using `subprocess` |
| **Reviewer/Critic Agent** | Challenges weak assumptions, checks whether the repro is truly minimal, verifies the fix plan is safe |
| **Fix Planner Agent** | Proposes a root-cause hypothesis, patch approach, and verification plan |

### Tool Usage

Agents programmatically call tools such as:
- **File search** over logs/repo (reading `logs.txt`, `app.py`, `bug_report.json`)
- **Running scripts** (`subprocess.run` to execute `repro.py`)
- **Parsing logs / extracting stack traces** (Log Analyst Agent)

## Input Mode: Option A — Provided Mini-Repo

The `mini_repo/` directory contains:
- `app.py` — A small codebase with an intentionally introduced bug (KeyError due to payload schema change)
- `bug_report.json` — Bug report with title, description, expected vs actual behavior, environment, and reproduction hints
- `logs.txt` — Log dump containing at least one stack trace and red herring/noise lines

## Requirements

- Python 3.10+
- Groq API Key (free tier works)

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Key**
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=gsk_your_groq_api_key_here
   ```

## Running the System

```bash
python run_agents.py
```

## Outputs

### 1. Minimal Reproducible Artifact
- `mini_repo/repro.py` — A runnable script that fails consistently
- Run it: `cd mini_repo && python repro.py`
- Expected output: `KeyError: 'values'`

### 2. Structured Output (`output.json`)
Generated JSON file containing:
- **Bug summary** (symptoms, scope, severity)
- **Evidence** (log lines/stack trace excerpts)
- **Repro steps + repro artifact path**
- **Root-cause hypothesis** (with confidence)
- **Patch plan** (files/modules impacted, approach, risks)
- **Validation plan** (tests to add, regression checks)
- **Open questions / missing info**

### 3. Traceability
All agent decisions and tool calls are logged to the **console (stdout)**. The logs show:
- Which agent is running at each step
- LLM calls and retry attempts
- Reproduction script execution results
- Critic agent approval/rejection decisions
- State handoffs between agents

To view traces, simply observe the terminal output when running `python run_agents.py`.

## Project Structure

```
ASSESSMENT - 2/
├── run_agents.py           # Main orchestrator (coordinator)
├── requirements.txt        # Python dependencies
├── .env                    # API key (not committed)
├── output.json             # Generated structured output
├── README.md               # This file
├── agents/
│   ├── __init__.py         # Module exports
│   ├── llm.py              # LLM wrapper (Groq via LangChain)
│   ├── triage_agent.py     # Triage Agent
│   ├── log_analyst_agent.py# Log Analyst Agent
│   ├── repro_agent.py      # Reproduction Agent
│   ├── critic_agent.py     # Reviewer/Critic Agent
│   └── fix_planner_agent.py# Fix Planner Agent
└── mini_repo/
    ├── app.py              # Buggy application code
    ├── bug_report.json     # Bug report input
    ├── logs.txt            # Log file input
    └── repro.py            # Generated minimal repro script
```
