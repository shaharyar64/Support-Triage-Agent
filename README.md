# Support Triage Agent

An AI-powered support ticket triage system that classifies incoming tickets, searches a knowledge base, drafts a professional response, and routes each ticket to the right destination; all in under 5 seconds.

Built as a Forward Deployed Engineer take-home prototype using **LangChain**, **LangGraph**, and **GPT-4o-mini**.

---

## The Problem

Support teams at mid-size SaaS companies receive hundreds of tickets daily. Roughly 60% are repetitive: billing questions, password resets, API confusion, duplicate charges. Every one of them gets read from scratch by a human agent before a response is written.

The cost is twofold:

- **Slow response times:** agents spend time triaging before they start writing
- **Inconsistent quality:** the same ticket type gets different responses depending on who picks it up

An AI agent fits naturally here. Triage is pattern-matching. Drafting from a knowledge base is structured generation. Both are tasks where LLMs are reliable, and a human stays in the loop before anything gets sent.

---

## What It Does

Given a raw support ticket, the agent runs a four-step pipeline:

```
Raw Ticket
    |
    v
[Step 1] Classify
         category · urgency (1-5) · sentiment · one-line summary
    |
    v
[Step 2] Knowledge Base Lookup
         LLM decides when and how to call the search tool
         returns top 3 relevant KB articles
    |
    v
[Step 3] Draft Response
         written from KB context only; no invented policies
    |
    v
[Step 4] Route
         urgency >= 4 OR sentiment = angry  ->  Escalate to Human
         otherwise                          ->  Auto-resolve eligible
    |
    v
Structured Output
```

---

## Screenshots

### Home: Ready to Analyze

![Home screen showing the Support Triage Agent UI with sidebar sample tickets and the main ticket input area](diagrams/ss-home.png)

### Escalation Result: Angry Billing Dispute

The agent identifies billing category, urgency 5, angry sentiment, and immediately flags for human review. The draft grounds its response in KB articles about refund policy and duplicate charges.

![Result screen showing an angry refund demand ticket classified as Billing/Critical/Angry with escalation banner](diagrams/ss-escalate.png)

### Auto-Resolve Result: Simple Password Reset

Low urgency, neutral sentiment, clean draft pulled from KB. No escalation needed.

![Result screen showing a simple password reset ticket classified as Account/Low/Neutral with auto-resolve routing](diagrams/ss-auto-resolve.png)

---

## Architecture

The system separates three concerns deliberately:

| Step | Mechanism | Why |
| --- | --- | --- |
| Classification | `with_structured_output()` + Pydantic | Typed, validated output; not fragile JSON parsing |
| KB Lookup + Draft | LangGraph `create_agent` loop | LLM decides tool call timing and query; true agentic behavior |
| Routing | Deterministic rule | Escalation has business consequences; thresholds should be human-set |

See [diagrams/architecture.md](diagrams/architecture.md) for the full Mermaid flowchart and sequence diagram.

### Agent Loop Detail

The LangGraph agent uses a ReAct pattern. The LLM receives the ticket and classification context, decides to call `search_knowledge_base` with relevant keywords, reads the returned articles, and drafts a response grounded in that content. It can call the tool multiple times if needed; for example, once for billing policy and once for refund steps.

```
LLM receives ticket + classification
       |
       v
  calls search_knowledge_base(query, category)
       |
       v
  reads ToolMessage with top 3 KB articles
       |
       v
  drafts final response (no invented policies)
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | `gpt-4o-mini` via `langchain-openai` |
| Classification | `ChatOpenAI.with_structured_output()` + Pydantic model |
| Agent Loop | `langchain.agents.create_agent` (LangGraph ReAct) |
| KB Search Tool | LangChain `@tool` decorator; keyword-scored JSON search |
| Escalation Rule | Pure Python; deterministic, not model-driven |
| UI | Streamlit |
| Config | `python-dotenv` |

---

## Project Structure

```
support-triage-agent/
├── app.py                      # Streamlit UI
├── main.py                     # CLI entry point (single ticket + batch mode)
├── requirements.txt
├── .env.example
├── agent/
│   ├── pipeline.py             # Orchestrator: runs all 4 steps
│   ├── classifier.py           # Step 1: structured classification via Pydantic
│   ├── tools.py                # Step 2: KB search LangChain @tool
│   └── responder.py            # Step 4: escalation rule
├── data/
│   ├── knowledge_base.json     # 20 mock KB articles (billing, technical, account)
│   └── tickets.json            # 15 sample tickets for demo and batch testing
├── diagrams/
│   ├── architecture.md         # Mermaid flowchart + sequence diagram
│   ├── ss-home.png             # UI screenshot: empty state
│   ├── ss-escalate.png         # UI screenshot: escalation result
│   └── ss-auto-resolve.png     # UI screenshot: auto-resolve result
```

---

## Tradeoffs and Limitations

**KB search is keyword-based, not semantic.** A customer who writes "my card keeps getting rejected" may not match the "Payment Methods and Failed Payments" article reliably. Semantic search with embeddings (ChromaDB + OpenAI embeddings) would fix this.

**Drafts can hallucinate when KB coverage is thin.** If no relevant article is found, the model fills gaps. A confidence signal on KB retrieval quality would flag these cases for human review.

**Escalation thresholds are manually set.** Urgency 4 as the cutoff is a reasonable starting point. A production system would tune these based on historical escalation outcomes.

**No conversation history.** Each ticket is analyzed in isolation. If a customer has written in five times about the same issue, the agent has no context. A production system would pull prior interactions before drafting.

**English only.** No multi-language support in this prototype.

---

## What Would Improve With More Time

- **Semantic KB search** using embeddings for query-to-article similarity
- **Confidence scoring** on classification; defer to human when the model is uncertain
- **Feedback loop:** support agents mark drafts good or bad to improve prompts over time
- **Conversation history:** pull prior tickets for the same customer before drafting
- **Admin KB interface:** web UI to add and edit knowledge base articles without touching JSON

---

## Setup

**Requirements:** Python 3.10+, an OpenAI API key

```bash
# 1. Enter the project directory
cd support-triage-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure your API key
cp .env.example .env
```

Open `.env` and add your key:

```
OPENAI_API_KEY=your-key-here
```

---

## Running the App

### Streamlit UI (recommended for demo)

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser. Use the sidebar to load any of the 15 sample tickets or paste your own text.

### CLI: Single Ticket

```bash
python main.py "I was charged twice this month and nobody has responded. I want a refund NOW."
```

### CLI: Batch Mode

Runs all 15 sample tickets and prints results sequentially:

```bash
python main.py --batch data/tickets.json
```

---

## Sample Output

```text
CLASSIFICATION
  Category  : BILLING
  Urgency   : 4/5
  Sentiment : Angry
  Summary   : Customer was charged twice and is demanding an immediate refund.

KNOWLEDGE BASE SOURCES
  [KB001] How to Request a Refund
  [KB002] Understanding Your Invoice
  [KB004] Duplicate or Unexpected Charges

DRAFT RESPONSE
  I understand your frustration and I sincerely apologize for the duplicate
  charge. This can happen when a failed payment is retried automatically.
  To process your refund, please share your invoice number and a screenshot
  of the duplicate charge. Refunds are typically processed within 5-7
  business days once confirmed.

ROUTING DECISION
  [ESCALATE] High urgency (4/5) + Angry customer sentiment
  Requires human review before sending.
```
