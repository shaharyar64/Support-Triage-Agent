import json

from langchain_core.messages import AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from agent.classifier import classify_ticket
from agent.prompts import AGENT_SYSTEM, AGENT_USER_TEMPLATE
from agent.responder import escalation_reason, should_escalate
from agent.tools import search_knowledge_base


def run(ticket_text: str) -> dict:
    # Step 1: Structured classification - typed, deterministic, separate from the agent loop
    classification = classify_ticket(ticket_text)

    # Step 2: Agent loop - LLM decides when and how to call search_knowledge_base
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)
    agent = create_agent(
        model=llm,
        tools=[search_knowledge_base],
        system_prompt=AGENT_SYSTEM,
    )

    user_message = AGENT_USER_TEMPLATE.format(
        category=classification.category,
        ticket=ticket_text,
    )

    result = agent.invoke({"messages": [("user", user_message)]})
    messages = result["messages"]

    # Extract final draft - last AIMessage with no tool_calls (the agent's final answer)
    draft = next(
        (
            m.content
            for m in reversed(messages)
            if isinstance(m, AIMessage) and not getattr(m, "tool_calls", [])
        ),
        "",
    )

    # Collect all KB articles the agent retrieved across all tool calls in the loop
    kb_articles: list[dict] = []
    seen_ids: set[str] = set()
    for m in messages:
        if isinstance(m, ToolMessage):
            try:
                articles = json.loads(m.content)
                for a in articles:
                    article_id = a.get("id", "")
                    if article_id not in seen_ids:
                        seen_ids.add(article_id)
                        kb_articles.append(a)
            except (json.JSONDecodeError, TypeError):
                pass

    escalate = should_escalate(classification)

    return {
        "classification": {
            "category": classification.category,
            "urgency": classification.urgency,
            "sentiment": classification.sentiment,
            "summary": classification.summary,
        },
        "kb_articles_used": kb_articles,
        "draft_response": draft,
        "requires_human_review": escalate,
        "escalation_reason": escalation_reason(classification) if escalate else None,
    }
