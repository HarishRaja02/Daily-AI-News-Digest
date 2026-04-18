# Daily AI News Agent

A full-stack AI news automation project built with Flask, LangChain, LangGraph, and a simple HTML/CSS/JavaScript frontend.

## Features

- Fetches top AI news articles from NewsAPI
- Summarizes news with Groq or OpenAI through LangChain
- Uses a LangGraph multi-agent workflow
- Formats summaries into a professional email digest
- Sends the digest by email with SMTP
- Supports multiple subscriber email addresses for local development
- Supports manual trigger from the frontend
- Supports automatic daily execution on Vercel with Cron Jobs

## Project Structure

```text
daily-ai-news-agent/
+-- api/
¦   +-- index.py
+-- app.py
+-- scheduler.py
+-- config.py
+-- subscriptions.py
+-- requirements.txt
+-- vercel.json
+-- README.md
+-- data/
¦   +-- subscribers.json
+-- pipeline/
¦   +-- __init__.py
¦   +-- agents.py
¦   +-- graph.py
¦   +-- prompts.py
¦   +-- state.py
¦   +-- tools.py
+-- templates/
¦   +-- index.html
+-- static/
    +-- css/
    ¦   +-- style.css
    +-- js/
        +-- script.js
```

## Environment Variables

Set these in your local environment or Vercel dashboard:

- `LLM_PROVIDER`
- `GROQ_API_KEY`
- `GROQ_MODEL`
- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `NEWS_API_KEY`
- `EMAIL`
- `EMAIL_PASSWORD`
- `EMAIL_TO`
- `SMTP_SERVER`
- `SMTP_PORT`
- `CRON_SECRET`

Recommended default:

- `LLM_PROVIDER=groq`

## Example .env

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini

NEWS_API_KEY=your_news_api_key_here
EMAIL=your_email@gmail.com
EMAIL_PASSWORD=your_app_password_here
EMAIL_TO=your_email@gmail.com

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
CRON_SECRET=your_random_secret_here
```

## Local Run

```bash
pip install -r requirements.txt
python app.py
```

## Vercel Deployment

This project is configured for Vercel.

### Files used by Vercel

- `api/index.py` exposes the Flask app
- `vercel.json` sets rewrites and the daily cron job
- `/api/cron` is the protected route that the Vercel cron job calls

### Deploy steps

1. Push the project to GitHub
2. Import the repository into Vercel
3. Add the required environment variables in the Vercel dashboard
4. Deploy

### Required environment variables on Vercel

- `LLM_PROVIDER=groq`
- `GROQ_API_KEY=your_groq_key`
- `GROQ_MODEL=llama-3.1-8b-instant`
- `NEWS_API_KEY=your_news_api_key`
- `EMAIL=your_gmail@gmail.com`
- `EMAIL_PASSWORD=your_gmail_app_password`
- `EMAIL_TO=your_email@example.com`
- `SMTP_SERVER=smtp.gmail.com`
- `SMTP_PORT=587`
- `CRON_SECRET=some-long-random-secret`

### Daily schedule

`vercel.json` currently uses:

```json
{
  "path": "/api/cron",
  "schedule": "0 9 * * *"
}
```

That means the digest is triggered once per day at 9:00 UTC.

## Subscribers

The subscriber UI still works for local development.

Important for deployment:

- Vercel serverless functions should not rely on local file storage for persistent subscriber data
- For reliable production subscriber storage, use a database later
- For now, the best production setup is to use `EMAIL_TO` for the recipient

## Notes

- `pipeline/tools.py` keeps external tools independent to simulate an MCP-style architecture
- `scheduler.py` still exists for local scheduling, but Vercel uses `/api/cron` instead
