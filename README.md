# RBI Circular Alert Bot

> A lightweight Python monitor that watches the Reserve Bank of India circular index and sends an email only when the newest circular changes.

**Built with:** Python · Requests · Beautiful Soup · Gmail SMTP · Render-ready worker process

## What it does

1. Reads the RBI's public [circular index](https://m.rbi.org.in/scripts/bs_circularindexdisplay.aspx).
2. Establishes the latest circular as its baseline when it first starts.
3. Checks again on a configurable interval and emails an alert when the latest title changes.
4. Handles temporary network or SMTP failures without stopping the monitor.

## Quick start

```bash
git clone https://github.com/nehalsinghpunjabi/rbi-alert-bot.git
cd rbi-alert-bot
python -m venv .venv
```

Activate the environment, then install the dependencies:

```bash
pip install -r requirements.txt
```

Set these environment variables in your shell or deployment platform:

```text
ALERT_EMAIL=your-gmail-address@gmail.com
GMAIL_APP_PASSWORD=your-16-character-gmail-app-password
ALERT_RECIPIENT=optional-recipient@example.com
POLL_SECONDS=60
```

`ALERT_RECIPIENT` defaults to `ALERT_EMAIL`; `POLL_SECONDS` defaults to 60. Use a Gmail app password—not your normal Gmail password—and never commit credentials.

Run the worker:

```bash
python rbi_email_bot.py
```

## Deployment

The bot can run as a background worker on Render or another Python host. Configure the same environment variables in the host's secret manager, then use `python rbi_email_bot.py` as the worker command.

## Project structure

- `rbi_email_bot.py` — monitor, change detection and Gmail alert delivery.
- `requirements.txt` — Python dependencies.

## Scope and limitations

The bot tracks the newest title on RBI's mobile circular-index page. It does not archive circulars, interpret regulations, or guarantee delivery if the source page, email provider, or deployment host is unavailable.
