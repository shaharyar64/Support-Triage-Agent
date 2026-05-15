import json
import os
from langchain.tools import tool


def _load_kb() -> list[dict]:
    kb_path = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.json")
    with open(kb_path, encoding="utf-8") as f:
        return json.load(f)


@tool
def search_knowledge_base(query: str, category: str = "general") -> str:
    """Search the internal knowledge base for relevant help articles.
    Use this to find articles relevant to a customer support ticket before drafting a response.
    Args:
        query: Keywords or a short description of the issue to search for.
        category: One of 'billing', 'technical', 'account', or 'general'.
    """
    kb = _load_kb()
    query_words = set(query.lower().split())

    def score(article: dict) -> int:
        text = (article["title"] + " " + article["content"]).lower()
        cat_bonus = 2 if article.get("category") == category else 0
        keyword_hits = sum(1 for w in query_words if w in text)
        return keyword_hits + cat_bonus

    ranked = sorted(kb, key=score, reverse=True)
    top = [a for a in ranked if score(a) > 0][:3]

    if not top:
        top = [a for a in kb if a.get("category") == category][:2]

    return json.dumps(top, indent=2)
