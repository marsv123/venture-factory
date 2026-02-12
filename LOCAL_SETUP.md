# Venture Factory V2.5.9 — Local Setup Guide

Complete step-by-step guide to run Venture Factory on your local machine.

---

## Prerequisites

Before starting, make sure you have:

| Requirement | Check Command | Minimum Version |
|-------------|---------------|-----------------|
| Python | `python --version` | 3.10+ |
| pip | `pip --version` | 21.0+ |

### Installing Python (if needed)

**macOS:**
```bash
brew install python@3.11
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

**Windows:**
Download from [python.org](https://www.python.org/downloads/) — check "Add to PATH" during install.

---

## Step 1: Download and Extract

### Option A: From Claude (you have the zip)

```bash
# Navigate to your projects folder
cd ~/Projects  # or wherever you keep code

# Unzip the package
unzip venture_factory_v259_final.zip

# Enter the directory
cd venture_factory_v259
```

### Option B: If you need to download again

The package is available at:
`/mnt/user-data/outputs/venture_factory_v259_final.zip`

---

## Step 2: Create Virtual Environment

**Why?** Keeps dependencies isolated. Won't mess with your system Python.

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

---

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `streamlit` — Web UI framework
- `anthropic` — Claude API client
- `langchain-anthropic` — For agent orchestration
- `httpx` — HTTP client for Grok/Gemini APIs
- `python-docx` — Word document parsing
- `tiktoken` — Token counting
- `tenacity` — Retry logic
- `cachetools` — Caching
- `numpy` — For financial calculations

**Expected time:** 1-2 minutes

---

## Step 4: Configure API Keys

### 4.1 Create your .env file

```bash
cp .env.example .env
```

### 4.2 Edit .env with your keys

Open `.env` in your editor:

```bash
# macOS
open -e .env

# Linux
nano .env

# Windows
notepad .env

# Or use VS Code
code .env
```

### 4.3 Add your API keys

```env
# REQUIRED — Without this, nothing works
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx

# RECOMMENDED — Enables web search during debates
PERPLEXITY_API_KEY=pplx-xxxxxxxxxxxxx

# OPTIONAL — For full cross-check panel
XAI_API_KEY=xai-xxxxxxxxxxxxx
GOOGLE_API_KEY=AIzaxxxxxxxxxxxxx
```

### Where to get API keys:

| Provider | URL | Free Tier |
|----------|-----|-----------|
| **Anthropic** | [console.anthropic.com](https://console.anthropic.com) | $5 credit |
| **Perplexity** | [perplexity.ai/settings/api](https://www.perplexity.ai/settings/api) | Limited free |
| **xAI (Grok)** | [console.x.ai](https://console.x.ai) | $25/month free |
| **Google (Gemini)** | [aistudio.google.com](https://aistudio.google.com/app/apikey) | Free tier |

**Minimum to run:** Just `ANTHROPIC_API_KEY`

**Recommended:** Add `PERPLEXITY_API_KEY` for web search

**Full power:** All four keys for complete cross-check panel

---

## Step 5: Run the App

```bash
streamlit run app.py
```

**Expected output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

Your browser should open automatically. If not, go to: **http://localhost:8501**

---

## Step 6: First Run Test

1. **Select Mode:** Choose "🔍 Evaluate Mode" (simpler for testing)

2. **Founder Profile:** Enter quick details:
   - Skills: "Python, full-stack"
   - Budget: "€20,000"
   - Time: "Full-time"
   - Team: "Solo"

3. **Add an Idea:** Paste a simple test idea:
   ```
   Name: Invoice Automation for Freelancers
   Description: Auto-generate and send invoices from time tracking data
   Target Customer: Freelance developers and designers
   Problem: Freelancers waste 2-3 hours/month on invoicing
   Solution: Connect to Toggl/Clockify, auto-generate PDF invoices, send via email
   ```

4. **Run Pipeline:** Watch it go through each stage

5. **Check Results:** See the scores, debate transcript, and recommendations

---

## Stopping the App

Press `Ctrl+C` in the terminal to stop the server.

---

## Restarting Later

```bash
# Navigate to the folder
cd ~/Projects/venture_factory_v259

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows

# Run the app
streamlit run app.py
```

---

## Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'streamlit'"

**Cause:** Virtual environment not activated or dependencies not installed.

**Fix:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

---

### Problem: "ANTHROPIC_API_KEY not found"

**Cause:** .env file missing or not configured.

**Fix:**
```bash
# Check if .env exists
ls -la .env

# If missing, create it
cp .env.example .env

# Edit and add your key
nano .env
```

---

### Problem: "Connection refused" or API errors

**Cause:** Invalid API key or rate limiting.

**Fix:**
1. Double-check your API key (no extra spaces)
2. Verify key is active at provider's console
3. Check you have credits remaining

---

### Problem: "Port 8501 already in use"

**Cause:** Another Streamlit app is running.

**Fix:**
```bash
# Kill existing Streamlit processes
pkill -f streamlit

# Or use a different port
streamlit run app.py --server.port 8502
```

---

### Problem: Slow performance / timeouts

**Cause:** API latency or too many concurrent requests.

**Fix:**
1. Check your internet connection
2. Reduce number of ideas being evaluated
3. Try running without cross-check panel (faster)

---

### Problem: "Import error: cannot import from src.config"

**Cause:** Running from wrong directory.

**Fix:**
```bash
# Make sure you're in the right folder
pwd
# Should show: .../venture_factory_v259

# If not, navigate there
cd ~/Projects/venture_factory_v259
```

---

## Configuration Options

You can customize behavior in `.env`:

```env
# Change default models
SWARM_MODEL=claude-sonnet-4-20250514
OPUS_MODEL=claude-opus-4-20250514
GROK_MODEL=grok-3
GEMINI_MODEL=gemini-2.0-flash-exp

# Cross-check mode: "panel" (all 3), "opus", "grok", or "gemini"
CROSS_CHECK_MODE=panel

# Execution limits
CODE_EXECUTION_TIMEOUT=10
MAX_SEARCHES_PER_ROUND=5
```

---

## Cost Monitoring

The app shows cost in EUR at the bottom of each stage.

**Typical costs:**
| Action | Cost |
|--------|------|
| YC Filter (per idea) | ~€0.02 |
| Swarm Debate (per idea) | ~€0.85 |
| Cross-Check Panel (per idea) | ~€0.55 |
| **Full pipeline (5 ideas)** | **~€7-10** |

Set a mental budget before running. You can stop after any stage.

---

## File Structure Reference

```
venture_factory_v259/
├── app.py                 # Main Streamlit UI (run this)
├── requirements.txt       # Python dependencies
├── .env.example          # Template for API keys
├── .env                  # Your actual API keys (create this)
├── README.md             # Quick reference
├── HOW_IT_WORKS.md       # Detailed system explanation
├── LOCAL_SETUP.md        # This file
└── src/
    ├── __init__.py
    ├── config.py         # All settings and prompts
    └── agents/
        ├── __init__.py
        └── swarm.py      # Core debate engine
```

---

## Next Steps After Setup

1. **Test with a throwaway idea** — Make sure everything works
2. **Add more API keys** — For full cross-check panel
3. **Read HOW_IT_WORKS.md** — Understand what each stage does
4. **Run your real idea** — Get actual validation

---

## Getting Help

If you hit issues:

1. Check the terminal for error messages
2. Look at the Troubleshooting section above
3. Verify your API keys are valid and have credits

---

**You're ready to ship! 🚀**
