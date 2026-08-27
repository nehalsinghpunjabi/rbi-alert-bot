"""Monitor the RBI circular index and email when its newest circular changes."""

import os
import smtplib
import time
from email.mime.text import MIMEText

import requests
from bs4 import BeautifulSoup

URL = "https://m.rbi.org.in/scripts/bs_circularindexdisplay.aspx"
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "60"))
EMAIL = os.environ["ALERT_EMAIL"]
APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
RECIPIENT = os.getenv("ALERT_RECIPIENT", EMAIL)

last_title = None


def send_email(subject: str, message: str) -> None:
    """Send an alert using a Gmail app password, never a normal account password."""
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = RECIPIENT
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, APP_PASSWORD)
        server.sendmail(EMAIL, [RECIPIENT], msg.as_string())


def get_latest_circular() -> str | None:
    """Return the newest circular title from the RBI mobile circular index."""
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for link in soup.find_all("a"):
        title = link.get_text(strip=True)
        if len(title) > 20:
            return title
    return None


def check_rbi() -> None:
    """Establish a baseline once, then alert only when the newest title changes."""
    global last_title
    latest = get_latest_circular()
    if not latest:
        print("No circular title found; will retry.")
        return
    if last_title is None:
        last_title = latest
        print("Tracking latest circular:", latest)
        return
    if latest == last_title:
        print("No new circular -", time.ctime())
        return
    message = f"""NEW RBI CIRCULAR DETECTED

Title:
{latest}

Index:
{URL}

Detected at:
{time.ctime()}
"""
    send_email("RBI Circular Alert", message)
    print("New circular detected:", latest)
    last_title = latest


def main() -> None:
    print(f"RBI Circular Monitor started; checking every {POLL_SECONDS} seconds.")
    while True:
        try:
            check_rbi()
        except (requests.RequestException, smtplib.SMTPException) as error:
            print(f"Check failed: {error}")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
