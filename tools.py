import os
import requests
import smtplib
from email.message import EmailMessage


def news_fetch_tool(api_key, query="artificial intelligence", page_size=7):
    """Fetches AI news headlines and article links from an external news API.
    This simulates an external MCP tool separated from agent logic.
    """
    if not api_key:
        raise ValueError("NEWS_API_KEY is required to fetch news.")

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "pageSize": page_size,
        "sortBy": "publishedAt",
        "language": "en",
        "apiKey": api_key,
    }

    response = requests.get(url, params=params, timeout=15)
    if response.status_code != 200:
        raise ConnectionError(f"News API error: {response.status_code} {response.text}")

    data = response.json()
    if data.get("status") != "ok":
        raise ValueError("Unable to fetch news: %s" % data.get("message", "unknown error"))

    articles = []
    for item in data.get("articles", []):
        articles.append({
            "title": item.get("title", "Untitled"),
            "url": item.get("url", ""),
            "content": item.get("description") or item.get("content") or "",
        })
    return articles


def email_send_tool(from_address, password, to_address, subject, body):
    """Sends an email via SMTP. This simulates an external MCP tool for email delivery."""
    if not from_address or not password:
        raise ValueError("EMAIL and EMAIL_PASSWORD are required for email delivery.")
    if not to_address:
        raise ValueError("A destination email address is required.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = from_address
    message["To"] = to_address
    message.set_content(body)

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
        smtp.starttls()
        smtp.login(from_address, password)
        smtp.send_message(message)

    return True
