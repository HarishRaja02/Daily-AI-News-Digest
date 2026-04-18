import os
from datetime import datetime
from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from tools import news_fetch_tool, email_send_tool


class ResearchAgent:
    """Fetches fresh AI news and returns article metadata."""

    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY")

    def run(self):
        return news_fetch_tool(self.api_key, query="artificial intelligence OR AI", page_size=8)


class SummarizerAgent:
    """Summarizes each AI news article using LangChain + ChatOpenAI."""

    def __init__(self):
        self.model = ChatOpenAI(temperature=0.3)
        self.prompt = PromptTemplate(
            input_variables=["title", "url", "content"],
            template=(
                "You are an assistant that summarizes AI news articles for a daily briefing.\n"
                "Title: {title}\n"
                "URL: {url}\n"
                "Content: {content}\n"
                "Provide a concise summary in 2-3 sentences and highlight the main AI insight."
            ),
        )

    def run(self, articles):
        summaries = []
        for article in articles:
            content = article.get("content") or article.get("title")
            prompt_text = self.prompt.format(
                title=article.get("title", "Untitled Article"),
                url=article.get("url", ""),
                content=content,
            )
            summary_text = self.model.predict(prompt_text).strip()
            summaries.append({
                "title": article.get("title", "Untitled Article"),
                "url": article.get("url", ""),
                "summary": summary_text,
            })
        return summaries


class FormatterAgent:
    """Formats article summaries into a clean email subject and body."""

    def run(self, summaries):
        subject = f"Daily AI News Digest - {datetime.utcnow().date()}"
        body_lines = [
            "Hello,",
            "",
            "Here are today’s top AI news stories and summaries:",
            "",
        ]
        for index, item in enumerate(summaries, start=1):
            body_lines.extend([
                f"{index}. {item['title']}",
                f"Link: {item['url']}",
                f"Summary: {item['summary']}",
                "",
            ])

        body_lines.extend([
            "Stay informed with Daily AI News Agent.",
            "",
            "Best regards,",
            "Daily AI News Agent",
        ])

        return {"subject": subject, "body": "\n".join(body_lines)}


class EmailAgent:
    """Sends the formatted email message using SMTP."""

    def __init__(self):
        self.from_address = os.getenv("EMAIL")
        self.password = os.getenv("EMAIL_PASSWORD")
        self.to_address = os.getenv("EMAIL")

    def run(self, subject, body):
        email_send_tool(self.from_address, self.password, self.to_address, subject, body)
        return True
