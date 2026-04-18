from typing import Dict, List, TypedDict


class NewsState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes."""

    articles: List[Dict[str, str]]
    summaries: List[Dict[str, str]]
    email_content: Dict[str, str]
    email_status: str
