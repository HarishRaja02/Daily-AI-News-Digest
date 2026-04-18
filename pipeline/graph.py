from langgraph.graph import END, StateGraph

from pipeline.agents import EmailAgent, FormatterAgent, ResearchAgent, SummarizerAgent
from pipeline.state import NewsState


research_agent = ResearchAgent()
summarizer_agent = SummarizerAgent
formatter_agent = FormatterAgent()
email_agent = EmailAgent()


def fetch_news(state: NewsState) -> NewsState:
    """LangGraph node for fetching articles."""
    articles = research_agent.run()
    return {"articles": articles}


def summarize_news(state: NewsState) -> NewsState:
    """LangGraph node for summarizing fetched articles."""
    articles = state.get("articles", [])
    if not articles:
        raise ValueError("No articles available for summarization.")

    agent = summarizer_agent()
    summaries = agent.run(articles)
    return {"summaries": summaries}


def format_email(state: NewsState) -> NewsState:
    """LangGraph node for formatting the digest email."""
    summaries = state.get("summaries", [])
    email_content = formatter_agent.run(summaries)
    return {"email_content": email_content}


def send_email(state: NewsState) -> NewsState:
    """LangGraph node for sending the email."""
    email_content = state.get("email_content", {})
    if not email_content:
        raise ValueError("No email content available to send.")

    email_status = email_agent.run(email_content)
    return {"email_status": email_status}


def build_graph():
    """Build the LangGraph workflow."""
    workflow = StateGraph(NewsState)

    workflow.add_node("fetch_news", fetch_news)
    workflow.add_node("summarize_news", summarize_news)
    workflow.add_node("format_email", format_email)
    workflow.add_node("send_email", send_email)

    workflow.set_entry_point("fetch_news")
    workflow.add_edge("fetch_news", "summarize_news")
    workflow.add_edge("summarize_news", "format_email")
    workflow.add_edge("format_email", "send_email")
    workflow.add_edge("send_email", END)

    return workflow.compile()


def run_langgraph_pipeline():
    """Run the compiled LangGraph workflow once."""
    graph = build_graph()
    result = graph.invoke({})
    return {
        "articles_found": len(result.get("articles", [])),
        "summaries_created": len(result.get("summaries", [])),
        "email_status": result.get("email_status", "Unknown status"),
    }
