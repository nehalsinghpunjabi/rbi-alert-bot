import requests
from bs4 import BeautifulSoup
import time
import smtplib
from email.mime.text import MIMEText

URL = "https://m.rbi.org.in/scripts/bs_circularindexdisplay.aspx"

EMAIL = "nehalsinghpunjabi@gmail.com"
APP_PASSWORD = "rnusxujzcknfldxm"   # your Gmail app password (no spaces)

last_title = None


def send_email(subject, message):
    msg = MIMEText(message)
    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = EMAIL

    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(EMAIL, APP_PASSWORD)
    server.sendmail(EMAIL, EMAIL, msg.as_string())
    server.quit()


def get_latest_circular():
    page = requests.get(URL)
    soup = BeautifulSoup(page.text, "html.parser")

    links = soup.find_all("a")

    for link in links:
        text = link.text.strip()

        if len(text) > 20:   # circular titles are long
            return text

    return None


def check_rbi():
    global last_title

    latest = get_latest_circular()

    if last_title is None:
        last_title = latest
        print("Tracking latest circular:", latest)
        return

    if latest != last_title:
        message = f"""
🚨 NEW RBI CIRCULAR DETECTED

Title:
{latest}

Link:
{URL}

Detected At:
{time.ctime()}
"""
        send_email("🚨 RBI Circular Alert", message)

        print("New circular detected:", latest)

        last_title = latest
    else:
        print("No new circular -", time.ctime())


print("RBI Circular Monitor Started")

while True:
    check_rbi()
    time.sleep(60)