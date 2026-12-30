"""Monitor the RBI circular index and email when its newest circular changes."""

import os
import re
import smtplib
import time
from dataclasses import dataclass
from email.mime.text import MIMEText
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx"
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "60"))
EMAIL = os.environ["ALERT_EMAIL"]
APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"]
RECIPIENT = os.getenv("ALERT_RECIPIENT", EMAIL)

last_id = None


@dataclass(frozen=True)
class Circular:
    id: int
    number: str
    date: str
    department: str
    title: str
    link: str


def send_email(subject: str, message: str) -> None:
    """Send an alert using a Gmail app password, never a normal account password."""
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = RECIPIENT
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, APP_PASSWORD)
        server.sendmail(EMAIL, [RECIPIENT], msg.as_string())


def parse_circulars(html: str) -> list[Circular]:
    """Read the rows of RBI's circular index table, newest first."""
    circulars = []
    for row in BeautifulSoup(html, "html.parser").find_all("tr"):
        cells = row.find_all("td", recursive=False)
        link = cells[0].find("a", href=True) if len(cells) >= 4 else None
        match = link and re.search(r"CircularIndexDisplay\.aspx\?Id=(\d+)", link["href"], re.I)
        if not match:
            continue
        number, date, department, title = (cell.get_text(" ", strip=True) for cell in cells[:4])
        circulars.append(
            Circular(int(match[1]), number, date, department, title, urljoin(URL, link["href"]))
        )
    return sorted(circulars, key=lambda circular: circular.id, reverse=True)


def get_circulars() -> list[Circular]:
    """Download the index and return the circulars it lists, newest first."""
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    return parse_circulars(response.text)


def check_rbi() -> None:
    """Establish a baseline once, then alert for every circular added since."""
    global last_id
    circulars = get_circulars()
    if not circulars:
        print("WARNING: no circulars found; RBI may have changed its page. Will retry.")
        return
    if last_id is None:
        last_id = circulars[0].id
        print("Tracking latest circular:", circulars[0].title)
        return
    # RBI often issues several circulars together, so report all of them.
    new = [circular for circular in circulars if circular.id > last_id]
    if not new:
        print("No new circular -", time.ctime())
        return
    details = "\n\n".join(
        f"{c.title}\n{c.number}\n{c.date} - {c.department}\n{c.link}" for c in new
    )
    subject = "RBI Circular Alert" if len(new) == 1 else f"RBI Circular Alert: {len(new)} new"
    send_email(subject, f"NEW RBI CIRCULAR DETECTED\n\n{details}\n\nDetected at: {time.ctime()}\n")
    print("New circulars detected:", len(new))
    last_id = new[0].id


def main() -> None:
    print(f"RBI Circular Monitor started; checking every {POLL_SECONDS} seconds.")
    while True:
        try:
            check_rbi()
        except OSError as error:  # includes requests and SMTP errors
            print(f"Check failed: {error}")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
