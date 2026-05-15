from agent.classifier import TicketClassification

ESCALATION_URGENCY_THRESHOLD = 4
ESCALATION_SENTIMENTS = {"angry"}


def should_escalate(classification: TicketClassification) -> bool:
    return (
        classification.urgency >= ESCALATION_URGENCY_THRESHOLD
        or classification.sentiment in ESCALATION_SENTIMENTS
    )


def escalation_reason(classification: TicketClassification) -> str:
    reasons = []
    if classification.urgency >= ESCALATION_URGENCY_THRESHOLD:
        reasons.append(f"High urgency ({classification.urgency}/5)")
    if classification.sentiment in ESCALATION_SENTIMENTS:
        reasons.append("Angry customer sentiment")
    return " + ".join(reasons)
