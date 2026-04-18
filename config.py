import os

from dotenv import load_dotenv


load_dotenv()


class Config:
    """Centralized environment variable access."""

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
    EMAIL = os.getenv("EMAIL", "")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_TO = os.getenv("EMAIL_TO", EMAIL)
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    CRON_SECRET = os.getenv("CRON_SECRET", "")
    NEWS_ENDPOINT = "https://newsapi.org/v2/everything"
    NEWS_QUERY = "artificial intelligence OR generative AI OR OpenAI OR Anthropic OR Google DeepMind"
