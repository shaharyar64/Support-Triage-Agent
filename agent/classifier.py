from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from agent.prompts import CLASSIFIER_SYSTEM

_PROMPT = ChatPromptTemplate.from_messages([
    ("system", CLASSIFIER_SYSTEM),
    ("human", "Classify this support ticket:\n\n{ticket}"),
])


class TicketClassification(BaseModel):
    category: Literal["billing", "technical", "account", "general"] = Field(
        description="Primary category of the support ticket"
    )
    urgency: int = Field(
        ge=1, le=5,
        description="Urgency score 1 (low, routine question) to 5 (critical, data loss or outage)"
    )
    sentiment: Literal["positive", "neutral", "frustrated", "angry"] = Field(
        description="Overall customer sentiment detected in the ticket"
    )
    summary: str = Field(
        description="One concise sentence summarising the customer's core issue"
    )


def classify_ticket(ticket_text: str) -> TicketClassification:
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    chain = _PROMPT | llm.with_structured_output(TicketClassification)
    return chain.invoke({"ticket": ticket_text})
