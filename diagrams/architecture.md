## Agent Architecture

```mermaid
flowchart TD
    A([Raw Support Ticket]) --> B

    subgraph STEP1 ["Step 1 — Classify"]
        B[ChatOpenAI\nwith_structured_output]
        B --> C[TicketClassification\ncategory · urgency · sentiment · summary]
    end

    C --> D

    subgraph STEP2 ["Step 2 — Agent Loop  LLM decides tool calls"]
        D[LangGraph create_agent\ngpt-4o-mini]
        D -->|calls tool| E[search_knowledge_base\nkeyword-ranked JSON search]
        E -->|ToolMessage results| D
        D --> F[Draft Response\ngrounded in KB articles]
    end

    F --> G

    subgraph STEP3 ["Step 3 — Route  deterministic rule"]
        G{urgency >= 4\nor sentiment = angry?}
        G -->|Yes| H([Escalate to Human\nrequires_human_review: true])
        G -->|No| I([Auto-Resolve\ndraft ready to send])
    end

    style STEP1 fill:#f0f4ff,stroke:#6366f1
    style STEP2 fill:#f0fff4,stroke:#22c55e
    style STEP3 fill:#fff7f0,stroke:#f97316
```

## Data Flow

```mermaid
sequenceDiagram
    participant UI as Streamlit UI
    participant P as pipeline.run()
    participant C as classifier.py
    participant LLM as gpt-4o-mini
    participant T as tools.py (KB Search)
    participant R as responder.py

    UI->>P: ticket_text
    P->>C: classify_ticket(ticket_text)
    C->>LLM: with_structured_output(TicketClassification)
    LLM-->>C: category, urgency, sentiment, summary
    C-->>P: TicketClassification

    P->>LLM: create_agent invoke (with KB tool)
    LLM->>T: search_knowledge_base(query, category)
    T-->>LLM: top 3 KB articles (JSON)
    LLM-->>P: AIMessage (draft response)

    P->>R: should_escalate(classification)
    R-->>P: True / False

    P-->>UI: classification + kb_articles + draft + routing
```
