from datetime import datetime
from html import escape
from typing import Dict, List

from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from config import Config
from pipeline.prompts import SUMMARY_PROMPT
from pipeline.tools import email_send_tool, news_fetch_tool


class ResearchAgent:
    """Agent responsible for fetching current AI news."""

    def run(self) -> List[Dict[str, str]]:
        return news_fetch_tool()


class SummarizerAgent:
    """Agent responsible for summarizing each article with LangChain."""

    def __init__(self):
        self.llm = self._build_llm()
        self.chain = SUMMARY_PROMPT | self.llm

    def _build_llm(self):
        """Create the configured LLM client."""
        if Config.LLM_PROVIDER == "groq":
            if not Config.GROQ_API_KEY:
                raise ValueError("Missing GROQ_API_KEY environment variable.")

            return ChatGroq(
                model=Config.GROQ_MODEL,
                api_key=Config.GROQ_API_KEY,
                temperature=0.3,
            )

        if Config.LLM_PROVIDER == "openai":
            if not Config.OPENAI_API_KEY:
                raise ValueError("Missing OPENAI_API_KEY environment variable.")

            return ChatOpenAI(
                model=Config.OPENAI_MODEL,
                api_key=Config.OPENAI_API_KEY,
                temperature=0.3,
            )

        raise ValueError("Unsupported LLM_PROVIDER. Use 'groq' or 'openai'.")

    def run(self, articles: List[Dict[str, str]]) -> List[Dict[str, str]]:
        summaries = []

        for article in articles:
            response = self.chain.invoke(article)
            summaries.append(
                {
                    "title": article["title"],
                    "url": article["url"],
                    "summary": response.content.strip(),
                }
            )

        return summaries


class FormatterAgent:
    """Agent responsible for converting summaries into a professional email digest."""

    def _summary_to_html(self, summary: str) -> str:
        lines = [line.strip() for line in summary.splitlines() if line.strip()]
        bullets = []

        for line in lines:
            normalized = line
            if normalized.startswith("- "):
                normalized = normalized[2:]
            elif normalized.startswith("* "):
                normalized = normalized[2:]
            elif normalized.startswith("\u2022 "):
                normalized = normalized[2:]

            bullets.append(f"<li>{escape(normalized)}</li>")

        if not bullets:
            bullets.append(f"<li>{escape(summary.strip())}</li>")

        return "<ul>" + "".join(bullets) + "</ul>"

    def _summary_to_text(self, summary: str) -> str:
        lines = [line.strip() for line in summary.splitlines() if line.strip()]
        cleaned = []

        for line in lines:
            normalized = line
            if normalized.startswith("- "):
                normalized = normalized[2:]
            elif normalized.startswith("* "):
                normalized = normalized[2:]
            elif normalized.startswith("\u2022 "):
                normalized = normalized[2:]

            cleaned.append(f"- {normalized}")

        return "\n".join(cleaned) if cleaned else f"- {summary.strip()}"

    def run(self, summaries: List[Dict[str, str]]) -> Dict[str, str]:
        if not summaries:
            raise ValueError("No summaries available to format.")

        issue_date = datetime.now().strftime("%B %d, %Y")
        intro = (
            "Here is your curated roundup of today's notable AI developments, "
            "prepared for a quick, professional read."
        )

        article_cards = []
        text_sections = [
            "Daily AI News Digest",
            f"Issue Date: {issue_date}",
            "",
            intro,
            "",
        ]

        for index, item in enumerate(summaries, start=1):
            title = escape(item["title"])
            url = escape(item["url"], quote=True)
            summary_html = self._summary_to_html(item["summary"])
            summary_text = self._summary_to_text(item["summary"])

            article_cards.append(
                f"""
                <tr>
                  <td style="padding: 0 0 18px 0;">
                    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
                      style="background:#ffffff;border:1px solid #e5e7eb;border-radius:16px;">
                      <tr>
                        <td style="padding:24px;">
                          <div style="font-size:12px;letter-spacing:0.08em;text-transform:uppercase;color:#b45309;font-weight:700;margin-bottom:10px;">
                            Story {index}
                          </div>
                          <div style="font-size:22px;line-height:1.35;color:#111827;font-weight:700;margin-bottom:14px;">
                            {title}
                          </div>
                          <div style="font-size:15px;line-height:1.75;color:#374151;margin-bottom:18px;">
                            {summary_html}
                          </div>
                          <a href="{url}" style="display:inline-block;padding:12px 18px;background:#0f172a;color:#ffffff;text-decoration:none;border-radius:999px;font-size:14px;font-weight:700;">
                            Read Full Article
                          </a>
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
                """.strip()
            )

            text_sections.append(f"{index}. {item['title']}")
            text_sections.append(summary_text)
            text_sections.append(f"Read full article: {item['url']}")
            text_sections.append("")

        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
          <head>
            <meta charset="UTF-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0" />
            <title>Daily AI News Digest</title>
          </head>
          <body style="margin:0;padding:0;background:#f3f4f6;font-family:Arial,Helvetica,sans-serif;color:#111827;">
            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:#f3f4f6;">
              <tr>
                <td align="center" style="padding:32px 16px;">
                  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0"
                    style="max-width:760px;background:#fffaf2;border-radius:24px;overflow:hidden;border:1px solid #e5e7eb;">
                    <tr>
                      <td style="padding:36px 32px;background:linear-gradient(135deg,#fff7ed 0%,#e0f2fe 100%);border-bottom:1px solid #e5e7eb;">
                        <div style="font-size:12px;letter-spacing:0.12em;text-transform:uppercase;color:#9a3412;font-weight:700;margin-bottom:12px;">
                          Daily Briefing
                        </div>
                        <div style="font-size:34px;line-height:1.15;color:#0f172a;font-weight:800;margin-bottom:12px;">
                          Daily AI News Digest
                        </div>
                        <div style="font-size:15px;line-height:1.7;color:#475569;margin-bottom:10px;">
                          {escape(intro)}
                        </div>
                        <div style="font-size:13px;color:#64748b;">
                          Issue Date: {escape(issue_date)}
                        </div>
                      </td>
                    </tr>
                    <tr>
                      <td style="padding:28px 24px 16px 24px;">
                        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                          {''.join(article_cards)}
                        </table>
                      </td>
                    </tr>
                    <tr>
                      <td style="padding:0 32px 32px 32px;font-size:13px;line-height:1.7;color:#6b7280;">
                        This digest was generated automatically by the Daily AI News Agent.
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
            </table>
          </body>
        </html>
        """.strip()

        text_sections.append("This digest was generated automatically by the Daily AI News Agent.")
        text_content = "\n".join(text_sections)

        return {"html": html_content, "text": text_content}


class EmailAgent:
    """Agent responsible for sending the final email digest."""

    def run(self, email_content: Dict[str, str]) -> str:
        return email_send_tool(email_content)
