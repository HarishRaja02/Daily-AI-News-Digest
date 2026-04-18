import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

import requests

from config import Config
from subscriptions import get_recipients


def news_fetch_tool() -> List[Dict[str, str]]:
    """
    External tool for fetching AI news.

    This function is intentionally independent from the agents to simulate
    an MCP-style tool boundary, where tools are separate from orchestration.
    """
    if not Config.NEWS_API_KEY:
        raise ValueError("Missing NEWS_API_KEY environment variable.")

    params = {
        "q": Config.NEWS_QUERY,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 10,
        "apiKey": Config.NEWS_API_KEY,
    }

    response = requests.get(Config.NEWS_ENDPOINT, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()
    raw_articles = data.get("articles", [])

    articles = []
    for article in raw_articles[:10]:
        title = article.get("title")
        url = article.get("url")
        description = article.get("description") or "No description available."

        if title and url:
            articles.append(
                {
                    "title": title,
                    "url": url,
                    "description": description,
                }
            )

    if not articles:
        raise ValueError("No AI news articles found.")

    return articles[:5]


def email_send_tool(email_content: Dict[str, str]) -> str:
    """
    External tool for sending email.

    This function is intentionally kept separate from the agent logic to
    simulate an MCP-style external capability.
    """
    if not Config.EMAIL or not Config.EMAIL_PASSWORD:
        raise ValueError("Missing EMAIL or EMAIL_PASSWORD environment variables.")

    html_body = email_content.get("html", "")
    text_body = email_content.get("text", "")

    if not html_body or not text_body:
        raise ValueError("Email content must include both HTML and plain-text versions.")

    recipients = get_recipients()
    if not recipients:
        raise ValueError("No subscriber emails found. Add at least one recipient first.")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Daily AI News Digest"
    msg["From"] = Config.EMAIL
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT) as server:
        server.starttls()
        server.login(Config.EMAIL, Config.EMAIL_PASSWORD)
        server.sendmail(Config.EMAIL, recipients, msg.as_string())

    return f"Email sent successfully to {len(recipients)} recipient(s)"
