from langchain_core.prompts import ChatPromptTemplate


SUMMARY_PROMPT = ChatPromptTemplate.from_template(
    """
You are an AI news analyst.

Summarize the following AI news article for a daily email digest.
Write exactly 3 concise bullet points.
Keep the tone:
- professional
- clear
- informative
- easy to scan

Article title: {title}
Article url: {url}
Article description: {description}

Rules:
- Do not add a title
- Do not add an introduction
- Do not write "Daily AI News Digest"
- Do not use markdown headings
- Each bullet must begin with "- "
- Keep each bullet to one sentence

Return only the 3 bullets.
""".strip()
)
