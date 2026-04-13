# 🛒 Personalized Indian Ecommerce Shopping Agent

> A production-grade AI shopping assistant built with **Google ADK** and
> **Vertex AI Memory Bank** that remembers your preferences, budget, brand
> choices and city across sessions — getting smarter with every conversation.

---

## 🎯 What Makes This Special

Most shopping chatbots forget you the moment you close the browser.
This agent doesn't.

- **Session 1**: Tell Priya your name, city, budget and brand preference once
- **Session 2** (next day, fresh restart): She already knows everything about you

Powered by **Vertex AI Memory Bank** — Gemini extracts meaningful facts from
your conversations and stores them as structured long-term memories.

---

## 🏗️ Architecture

```
User Browser
      ↓ HTTPS
Flask Web App (Cloud Run)
      ↓
ShoppingOrchestrator "Priya"  ←── Vertex AI Memory Bank (Long-term)
      ├── ProductSearchSpecialist    ←── Vertex AI Sessions (Short-term)
      ├── DealFinderSpecialist
      └── OrderTrackingSpecialist
                  ↓
         MCP Toolbox (Cloud Run)
                  ↓
         AlloyDB for PostgreSQL
         50,000+ Indian products
         with vector embeddings
```

### Two-Layer Memory System

| Layer | Technology | Scope | When Saved |
|---|---|---|---|
| **Short-term** | Vertex AI Session Service | Within one conversation | Every message |
| **Long-term** | Vertex AI Memory Bank | Across all sessions | When session ends |

---

## ✨ Features

- 🤖 **Multi-agent architecture** — Orchestrator routes to 3 specialists
- 🧠 **Long-term personalization** — Remembers name, city, budget, brands, COD preference across sessions
- ⚡ **Low latency** — Persistent async event loop, memory saved only at session end (non-blocking background thread)
- 🇮🇳 **Built for India** — ₹ pricing, COD, GST-awareness, Hinglish, festival context
- 🔍 **Semantic search** — Vector embeddings find products by meaning not just keywords
- 🔧 **Safe DB access** — MCP Toolbox with parameterized SQL tools only
- 📦 **Order tracking** — Real-time status with emoji-driven updates
- 🏷️ **Deal hunting** — Discount-first discovery with quality filters (≥ 4.0)
- 💾 **Smart session end** — Auto-detects goodbye keywords, saves memory automatically

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| Agent Framework | Google ADK | Multi-agent orchestration |
| LLM | Gemini 2.5 Flash | Powers all 4 agents |
| Long-term Memory | Vertex AI Memory Bank | Cross-session personalization |
| Short-term Memory | Vertex AI Session Service | In-conversation context |
| Database | AlloyDB for PostgreSQL | Product catalog + vector search |
| Vector Search | pgvector + text-embedding-005 | Semantic product discovery |
| DB Tools | MCP Toolbox for Databases | Safe parameterized DB access |
| Web Framework | Flask | REST API + chat UI |
| Deployment | Google Cloud Run | Serverless hosting |

---

## 📁 Project Structure

```
shopping-agent/
├── app.py                     # Main Flask app + all 4 ADK agents
├── setup_engine.py            # One-time Agent Engine + Memory Bank setup
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Cloud Run container definition
├── .dockerignore              # Files excluded from Docker build
├── .env.example               # Environment variable template
│
├── templates/
│   └── index.html             # Chat UI (Priya interface)
│
├── database/
│   ├── 01_setup_alloydb.sh    # Create AlloyDB cluster and instance
│   ├── 02_extensions.sql      # Enable pgvector + google_ml_integration
│   ├── 03_schema.sql          # Create products and orders tables
│   ├── 04_load_data.sql       # Insert 50k+ products + sample orders
│   ├── 05_embeddings.sql      # Generate vector embeddings (run multiple times)
│   └── 06_verify.sql          # Verify setup with test queries
│
└── shopping-toolbox/
    └── tools.yaml             # MCP tool definitions for AlloyDB
```

---

## 🚀 Setup Guide

### Prerequisites

- Google Cloud project with billing enabled
- `gcloud` CLI installed and authenticated
- Python 3.11+

### Step 1 — Clone the repo

```bash
git clone https://github.com/RaviManjunatha/shopping-agent
cd shopping-agent
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 2 — Enable GCP APIs

```bash
export PROJECT_ID="your-project-id"
gcloud config set project $PROJECT_ID

gcloud services enable \
  alloydb.googleapis.com \
  aiplatform.googleapis.com \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com
```

### Step 3 — Set up AlloyDB

```bash
chmod +x database/01_setup_alloydb.sh
./database/01_setup_alloydb.sh
```

Then in **AlloyDB Studio**, run SQL files in order:

```
02_extensions.sql  →  Enable pgvector + google_ml_integration
03_schema.sql      →  Create products and orders tables
04_load_data.sql   →  Load 50k+ products and sample orders
05_embeddings.sql  →  Run repeatedly until count = 0
06_verify.sql      →  Confirm everything works
```

### Step 4 — Deploy MCP Toolbox

```bash
cd shopping-toolbox

export VERSION=0.27.0
curl -L -o toolbox \
  https://storage.googleapis.com/genai-toolbox/v$VERSION/linux/amd64/toolbox
chmod +x toolbox

# Update tools.yaml with your AlloyDB connection details
gcloud secrets create tools-shopping --data-file=tools.yaml

export IMAGE=us-central1-docker.pkg.dev/database-toolbox/toolbox/toolbox:latest
gcloud run deploy shopping-toolbox \
    --image $IMAGE \
    --service-account toolbox-identity \
    --region us-central1 \
    --set-secrets "/app/tools.yaml=tools-shopping:latest" \
    --args="--config=/app/tools.yaml","--address=0.0.0.0","--port=8080" \
    --allow-unauthenticated \
    --port 8080
```

### Step 5 — Create Agent Engine and Memory Bank

```bash
# Edit setup_engine.py:
# Run 1: Uncomment create() → run → copy engine name to .env
# Run 2: Uncomment update() → configure Memory Bank
python setup_engine.py
```

### Step 6 — Configure environment

```bash
cp .env.example .env
# Fill in all values in .env
```

```env
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=TRUE
REASONING_ENGINE_APP_NAME=projects/PROJECT_NUMBER/locations/us-central1/reasoningEngines/ENGINE_ID
AGENT_ENGINE_ID=ENGINE_ID
TOOLBOX_SERVER=https://your-toolbox-url.run.app
TOOLBOX_TOOLSET=shopping_toolset
```

### Step 7 — Run locally

```bash
python app.py
# Open http://localhost:5000
```

---

## 🧪 Sample Conversations

### First-time user — profile building
```
You:   Hi, I'm Sneha from Bangalore. COD preferred, budget ₹1500
Priya: Hi Sneha! Got it — COD under ₹1500 noted 👍
You:   Show me wireless earphones
Priya: [shows earphones under ₹1500 with COD — auto-applied!]
```

### Returning user — memory in action (new session, app restarted)
```
You:   Hi
Priya: Welcome back Sneha! 😊 Looking for something in Bangalore?
You:   Show me something I'd like
Priya: [auto-applies COD + ₹1500 + Bangalore — zero prompting!]
```

### Hinglish queries
```
You:   Sasta earphone dikhao ₹1000 ke andar
You:   Sabse zyada discount wala product dikhao
You:   Diwali ke liye gift chahiye ₹2000 mein
```

### Order tracking
```
You:   Track my order ORD-2025-001
You:   Show all orders for user_priya
```

### Session end — auto-saves memory
```
You:   That's all for now, bye!
Priya: See you next time! 👋
       [💾 Session saved to Memory Bank automatically]
```

---

## 🌐 Deploy to Cloud Run

```bash
gcloud run deploy shopping-agent \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 2Gi \
    --cpu 2 \
    --timeout 300 \
    --min-instances 1 \
    --set-env-vars "GOOGLE_CLOUD_PROJECT=PROJECT_ID" \
    --set-env-vars "GOOGLE_CLOUD_LOCATION=us-central1" \
    --set-env-vars "GOOGLE_GENAI_USE_VERTEXAI=TRUE" \
    --set-env-vars "TOOLBOX_SERVER=YOUR_TOOLBOX_URL" \
    --set-env-vars "TOOLBOX_TOOLSET=shopping_toolset" \
    --set-secrets "REASONING_ENGINE_APP_NAME=reasoning-engine-app-name:latest" \
    --set-secrets "AGENT_ENGINE_ID=agent-engine-id:latest"
```

---

## ⚡ Latency Optimizations

| Optimization | Impact |
|---|---|
| Persistent async event loop | Eliminates 500ms+ per-request overhead |
| Memory saved only at session end | Zero memory I/O during active chat |
| Conversation vs Shopping mode | Simple chats get instant replies, no tool calls |
| `debug=False, threaded=True` | Better concurrent request handling |
| `--min-instances 1` on Cloud Run | No cold starts |

---

## 🔑 Key Lessons Learned

- MCP Toolbox only supports `string`, `integer`, `float` — not `number`
- Use `--config` not `--tools-file` for newer Toolbox versions on Cloud Run
- Use `localStorage` to keep `user_id` stable across page reloads
- Memory Bank extracts structured facts, not raw conversation logs
- Never create a new `asyncio` event loop per Flask request — use one persistent loop

---

## 📊 Indian Product Catalog

| Category | Brands | Price Range | GST |
|---|---|---|---|
| Electronics | boAt, Sony, JBL, Noise, MI, realme, OnePlus | ₹500–₹50,000 | 18% |
| Fashion | Fabindia, Biba, Manyavar, Zara, H&M, Libas | ₹299–₹5,000 | 5% |
| Beauty | Mamaearth, WOW, Plum, Lakme, Himalaya | ₹199–₹2,500 | 18% |
| Grocery | Tata, Amul, Patanjali, Dabur, Britannia | ₹50–₹1,500 | 0% |

**Hero products for demo:**
- boAt Airdopes 141 TWS — ₹1299 (57% off)
- boAt Rockerz 255 Neckband — ₹899 (55% off)
- Mamaearth Vitamin C Serum — ₹499 (29% off)
- Fabindia Cotton Kurta Set — ₹1899 (32% off)
- Noise ColorFit Ultra Smartwatch — ₹1799 (55% off)

**Demo orders to track:**
- `ORD-2025-001` → 🏍️ Out for Delivery (UPI)
- `ORD-2025-002` → 🚚 Shipped (COD)
- `ORD-2025-003` → 🔧 Packed (Card)
- `ORD-2025-004` → 📦 Ordered (COD)

---

## 🗺️ Roadmap

- [ ] Firebase Authentication for real user accounts
- [ ] React Native mobile app
- [ ] Real Indian product catalog integration
- [ ] Price history tracking agent
- [ ] Proactive deal notifications
- [ ] Voice input support (Hinglish)
- [ ] WhatsApp integration

---

## 👤 Author

**Ravi Manjunatha**
- GitHub: [@RaviManjunatha](https://github.com/RaviManjunatha)

---

## 📄 License

MIT License — feel free to use, modify and build on this!

---

*Built with Google ADK, Vertex AI, AlloyDB and a lot of chai ☕*

*Inspired by the [Google ADK SCM Codelab](https://codelabs.developers.google.com/scm-alloydb-adk-memorybank)*
