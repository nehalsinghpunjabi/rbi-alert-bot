# RBI Circular Alert Bot

This is a Python bot that monitors the Reserve Bank of India (RBI) circular page and sends an email notification whenever a new circular is published.

## Features

* Checks the RBI circular page automatically
* Detects newly posted circulars
* Sends email alerts instantly
* Runs continuously on a cloud server

## How it works

1. The script fetches the RBI circular index page.
2. It reads the most recent circular title.
3. If a new circular appears, it sends an email alert.

## Files

* `rbi_alert_bot.py` – Main monitoring script
* `requirements.txt` – Python dependencies

## Dependencies

Install required packages with:

pip install -r requirements.txt

## Deployment

This project is deployed on Render as a background worker so it runs 24/7.

## Monitored Page

https://m.rbi.org.in/scripts/bs_circularindexdisplay.aspx
