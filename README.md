# MindFlayer

**Autonomous DevOps Autopilot** — AI agents that test, diagnose, and fix your code. From PR to production, zero human intervention.

Built for **Hack 'A' War** (GenAI x AWS) | Track 1.1: DevOps Autopilot

---

## What It Does

Point MindFlayer at a pull request. Five AI agents take over:

1. **Architect** — reads your codebase via GitHub MCP, builds a knowledge graph of every function, import, and dependency
2. **Scripter** — generates targeted E2E test plans using AWS Bedrock LLMs, informed by past test plans (RAG)
3. **Tester** — executes tests in a real Chromium browser via Playwright MCP
4. **Healer** — performs root cause analysis on failures, proposes code fixes with confidence scores, learns from past fixes (RAG)
5. **Courier** — creates GitHub issues for failures, opens fix PRs with generated test files, notifies Slack and Telegram

Control everything from Telegram:

```
/prs              → list open pull requests
/run 1            → trigger pipeline for PR #1
/status           → check results
/ask auth         → query the knowledge graph
/impact auth.js   → blast radius analysis
/deadcode         → find unreachable code
/graph            → architecture overview
```

---

## Architecture

```
Telegram / Dashboard
        |
        v
  Next.js API (localhost:3000)
        |
   Orchestrator
   |    |    |    |    |
   v    v    v    v    v
 Arch  Script Test  Heal  Courier
   |    |     |     |      |
   v    v     v     v      v
GitHub Bedrock Playwright Bedrock GitHub
 MCP   LLM    MCP        LLM    MCP
        |                  |
        v                  v
   Axon Graph        OpenSearch RAG
  (localhost:8420)   (vector memory)
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, React 18, Tailwind CSS, Framer Motion, Radix UI |
| Real-time | Socket.IO (live pipeline updates) |
| Graph Viz | react-force-graph-2d (architecture timeline) |
| AI Engine | FastAPI + LangGraph (Python) |
| LLMs | AWS Bedrock — Qwen3 Coder (Architect), DeepSeek v3.2 (Healer), GLM-5 (Judge) |
| Embeddings | Amazon Titan Embed Text v2 (1024-dim) |
| Database | Amazon DynamoDB (sessions, auth) |
| Vector Store | Amazon OpenSearch Serverless (RAG memory) |
| Knowledge Graph | Axon (AST-based code intelligence) |
| Browser Testing | Playwright MCP (headless Chromium) |
| Auth | NextAuth v4 + DynamoDB Adapter |
| Notifications | Telegram Bot, Slack Webhooks, Notion API |
| Code Integration | GitHub MCP (read repos, create PRs/issues) |

---

## AWS Services Used

| Service | Purpose |
|---|---|
| **Amazon Bedrock** | LLM inference (test plans, RCA, classification) |
| **Amazon DynamoDB** | Session persistence, user auth, timeline snapshots |
| **Amazon OpenSearch Serverless** | Vector search for RAG (past fixes + test plans) |
| **Amazon Titan Embeddings** | Text-to-vector for similarity search |
| **AWS CloudWatch** | Pipeline metrics and monitoring |

---

## Project Structure

```
mindflayer/
├── src/
│   ├── app/
│   │   ├── dashboard/        # Main pipeline dashboard
│   │   ├── timeline/         # Architecture evolution viewer
│   │   ├── auth/             # GitHub OAuth login
│   │   ├── pricing/          # Pricing page
│   │   └── api/
│   │       ├── agent/
│   │       │   ├── pipeline/ # POST — run full pipeline
│   │       │   ├── pull-requests/ # GET — list PRs
│   │       │   ├── axon/     # POST — knowledge graph queries
│   │       │   ├── timeline/ # GET/POST — architecture snapshots
│   │       │   ├── sessions/ # GET — session details
│   │       │   └── status/   # GET — agent health
│   │       ├── auth/         # NextAuth routes
│   │       ├── courier/      # PR/Issue creation
│   │       └── watchdog/     # Anomaly detection
│   ├── lib/
│   │   ├── mcp/
│   │   │   ├── orchestrator.ts      # Pipeline coordinator
│   │   │   ├── github-client.ts     # GitHub MCP client
│   │   │   ├── playwright-client.ts # Playwright MCP client
│   │   │   ├── test-runner.ts       # Test execution engine
│   │   │   ├── courier.ts           # PR/Issue agent
│   │   │   ├── axon-client.ts       # Knowledge graph client
│   │   │   ├── ai-engine-client.ts  # LangGraph API client
│   │   │   └── session-provider.ts  # DB provider factory
│   │   ├── notifications/
│   │   │   ├── telegram.ts  # Telegram Bot API
│   │   │   └── slack.ts     # Slack Webhooks
│   │   ├── notion/           # Notion reporting
│   │   └── db/               # User CRUD (DynamoDB/MongoDB)
│   └── components/           # UI components (shadcn/ui)
│
├── ai-engine/                # Python AI service
│   ├── server.py             # FastAPI server (port 8000)
│   ├── nodes/
│   │   ├── architect.py      # Test plan generation (Qwen3 Coder)
│   │   ├── healer.py         # Root cause analysis (DeepSeek v3.2)
│   │   ├── decision.py       # Failure classification (GLM-5)
│   │   ├── courier_decision.py
│   │   └── courier_execute.py
│   ├── memory/
│   │   ├── store_opensearch.py    # RAG storage (OpenSearch)
│   │   ├── retriever_opensearch.py # RAG retrieval (OpenSearch)
│   │   └── provider.py            # Vector DB factory
│   └── llm/
│       ├── client.py         # LLM provider config
│       └── embeddings.py     # Titan/OpenAI embeddings
│
├── scripts/
│   ├── telegram-bot.ts       # Telegram Boss Agent
│   ├── create-dynamodb-tables.ts
│   └── create-opensearch-indexes.py
│
└── .env                      # Configuration
```

---

## Setup

### Prerequisites

- Node.js 18+
- Python 3.11+
- AWS CLI configured with credentials
- GitHub Personal Access Token

### 1. Install dependencies

```bash
# Next.js app
npm install

# AI Engine
cd ai-engine
pip install -r requirements.txt
```

### 2. Configure environment

Create `.env` in the project root:

```env
# Auth
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=<generate-a-secret>
GITHUB_ID=<github-oauth-client-id>
GITHUB_SECRET=<github-oauth-client-secret>
GITHUB_PERSONAL_ACCESS_TOKEN=<github-pat>

# AWS
AWS_REGION=us-east-1
AWS_BEDROCK_REGION=us-east-1
DB_PROVIDER=dynamodb
DYNAMODB_TABLE_NAME=SentinelQA
DYNAMODB_NEXTAUTH_TABLE_NAME=SentinelQA-NextAuth

# AI Engine
AI_ENGINE_URL=http://localhost:8000

# Target repo
SENTINELQA_DEFAULT_OWNER=<github-username>
SENTINELQA_DEFAULT_REPO=<repo-name>
SENTINELQA_TARGET_URL=http://localhost:5173
NEXT_PUBLIC_DEFAULT_OWNER=<github-username>
NEXT_PUBLIC_DEFAULT_REPO=<repo-name>

# Integrations
SLACK_WEBHOOK_URL=<slack-webhook>
NOTION_TOKEN=<notion-token>
NOTION_DATABASE_ID=<notion-db-id>
TELEGRAM_BOT_TOKEN=<telegram-bot-token>
TELEGRAM_CHAT_ID=<telegram-chat-id>
AXON_API_URL=http://localhost:8420
```

Create `ai-engine/.env`:

```env
LLM_PROVIDER=bedrock
AWS_BEDROCK_REGION=us-east-1
EMBEDDING_PROVIDER=bedrock
VECTOR_PROVIDER=opensearch
OPENSEARCH_ENDPOINT=<opensearch-endpoint>
```

### 3. Provision AWS resources

```bash
# DynamoDB tables
npm run db:create-tables

# OpenSearch indexes
python scripts/create-opensearch-indexes.py
```

### 4. Index target repo with Axon

```bash
pip install axoniq
cd /path/to/target-repo
axon analyze . --no-embeddings
```

### 5. Run (5 terminals)

```bash
# Terminal 1: Dashboard
npm run dev

# Terminal 2: Target app
cd /path/to/target-repo && npx serve . -l 5173

# Terminal 3: Telegram bot
npm run telegram:bot

# Terminal 4: Axon knowledge graph
cd /path/to/target-repo && axon ui --watch --no-open

# Terminal 5: AI Engine
cd ai-engine && python server.py
```

| Service | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| Axon Graph | http://localhost:8420 |
| AI Engine Docs | http://localhost:8000/docs |

---

## Telegram Commands

| Command | Description |
|---|---|
| `/prs` | List open pull requests |
| `/run <number>` | Run pipeline for a PR |
| `/status` | Check last pipeline results |
| `/ask <question>` | Search the knowledge graph |
| `/impact <symbol>` | Blast radius analysis |
| `/deadcode` | Find unreachable code |
| `/graph` | Knowledge graph stats |
| `/help` | Show all commands |

---

## Pipeline Flow

```
1. Architect reads repo code via GitHub MCP
2. Axon enriches with knowledge graph (nodes, edges, communities)
3. Scripter generates E2E test plan via Bedrock (Qwen3 Coder)
   └── RAG: retrieves similar past test plans from OpenSearch
4. Playwright MCP executes tests in headless Chromium
5. If failures:
   a. Healer runs RCA via Bedrock (DeepSeek v3.2)
      └── RAG: retrieves similar past fixes from OpenSearch
   b. Courier creates GitHub Issue with failure report
6. Test Writer generates .spec.ts files + applies healer fixes
7. Courier opens fix PR on GitHub
8. Notifications sent to Telegram + Slack
9. Results logged to Notion database
10. Fix + test plan stored in OpenSearch for future RAG retrieval
```

---

## Architecture Timeline

The `/timeline` page visualizes how the codebase structure evolves over merged PRs:

- Force-directed graph showing files, functions, classes, and their relationships
- Timeline slider to scrub through snapshots
- Diff highlighting: green (added), red (removed), yellow (modified)
- PR metadata sidebar with stats comparison
- Powered by Axon knowledge graph snapshots stored in DynamoDB

---

## Database Provider Pattern

MindFlayer supports dual database backends via environment variables — no code changes needed to switch:

| Component | Env Var | Options |
|---|---|---|
| Auth + Sessions | `DB_PROVIDER` | `dynamodb` or `mongodb` |
| Vector Store (RAG) | `VECTOR_PROVIDER` | `opensearch` or `mongodb` |

All MongoDB code is preserved untouched. DynamoDB/OpenSearch implementations run in parallel.

---

## Team

Built by the MindFlayer team at Ramaiah Institute of Technology, Bengaluru.
