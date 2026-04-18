# Daily AI News Agent

A full-stack AI news automation project built with Flask, LangChain, LangGraph, and a simple HTML/CSS/JavaScript frontend.

## Features

- Fetches top AI news articles from NewsAPI
- Summarizes news with Groq or OpenAI through LangChain
- Uses a LangGraph multi-agent workflow
- Formats summaries into a professional email digest
- Sends the digest by email with SMTP
- Supports multiple subscriber email addresses
- Supports manual trigger from the frontend
- Supports scheduled execution with `scheduler.py`
- Ready for deployment on Render

## Project Structure

```text
daily-ai-news-agent/
├── app.py
├── scheduler.py
├── config.py
├── subscriptions.py
├── requirements.txt
├── render.yaml
├── README.md
├── data/
│   └── subscribers.json
├── pipeline/
│   ├── __init__.py
│   ├── agents.py
│   ├── graph.py
│   ├── prompts.py
│   ├── state.py
│   └── tools.py
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## Environment Variables

Set these in your local environment or Render dashboard:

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
```

## Local Run

```bash
pip install -r requirements.txt
python app.py
```

## Subscribers

The app now includes a simple subscriber system.

- Add your own email address
- Add your friends' email addresses
- Remove subscriber emails from the dashboard
- Send the digest to every saved subscriber automatically

Subscribers are stored in:

- `data/subscribers.json`

If no saved subscribers exist, the system falls back to `EMAIL_TO`.

## Automatic Daily Sending

To send the email automatically every day, run `scheduler.py` with an external scheduler.

Recommended setup:

- Flask app runs as a normal Render Web Service
- Daily email job runs as a Render Cron Job

Commands:

- Web service start command: `gunicorn app:app`
- Cron job command: `python scheduler.py`

Example daily schedule:

- `0 9 * * *`

This runs the job once every day at 9:00.

## Local Scheduling Option

If you want automatic sending from your own computer:

- Windows: Task Scheduler
- Linux or macOS: `cron`

Command:

```bash
python scheduler.py
```

## Render Deployment

### Web Service

- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`

### Cron Job

- Command: `python scheduler.py`
- Schedule: `0 9 * * *`

## Notes

- `pipeline/tools.py` keeps external tools independent to simulate an MCP-style architecture.
- `scheduler.py` runs the pipeline once and exits. It does not create any infinite loop.
