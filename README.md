# 📚 Bookly AI Support Agent

An AI-powered customer support agent for a fictional online bookstore, built with Claude (Anthropic) and Streamlit. Designed as a prototype demonstrating conversational AI design principles: tool-grounded responses, multi-turn information collection, and full observability into agent reasoning.

See [DESIGN.md](DESIGN.md) for the architecture overview, conversation design decisions, and production readiness analysis.

---

## Quick Start

### Prerequisites
- Python 3.11+
- An [Anthropic API key](https://console.anthropic.com/) (free tier works)

### Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/bookly-support-agent.git
cd bookly-support-agent

# Install dependencies
pip install -r requirements.txt

# Set your API key (do NOT commit this)
export ANTHROPIC_API_KEY=your-key-here
```

### Run

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. The sidebar shows a real-time audit log of all tool calls.

---

## Demo Scenarios

The agent supports three core flows. Try these to see it in action:

**1. Clarifying question** — The agent asks for missing information instead of guessing:
> "Hi, I need to check on my order"

**2. Order lookup with tool use** — The agent calls `lookup_order` and returns real data:
> "BK-10421"

**3. Multi-turn return flow** — The agent collects info, confirms, then takes action:
> "I'd like to return the Dune book, I ordered the wrong edition"

You can also click the starter buttons on the welcome screen to jump into any flow.

**Other orders to try:** `BK-10422` (shipped), `BK-10423` (past return window), `BK-10424` (processing), `BK-10425` (cancelled), `BK-10426` (eligible for return)

---

## Project Structure

```
├── app.py           # Streamlit chat UI + audit log sidebar
├── agent.py         # System prompt, tool schemas, API call + tool-use loop
├── tools.py         # Tool implementations (mock database lookups)
├── mock_data.py     # Fake orders, customer data, policy text
├── DESIGN.md        # Architecture & design document
├── requirements.txt # anthropic, streamlit
```

---

## Tech Stack
- **LLM**: Claude Sonnet (Anthropic API with tool use / function calling)
- **UI**: Streamlit with custom styling
- **Tools**: Three mock tools — `lookup_order`, `initiate_return`, `get_policy`
- **Data**: In-memory Python dictionaries (no database)
