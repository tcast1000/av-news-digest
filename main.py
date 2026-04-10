"""
main.py — AV News Digest
Run once:   python main.py
Run on schedule (8 AM PST daily):  python main.py --schedule

For automated daily delivery, prefer using Windows Task Scheduler
via setup_task.bat rather than leaving this process running.
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("av_digest.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)


def run_digest() -> None:
    """Fetch news and send the email digest."""
    from scraper import fetch_all_sections
    from email_sender import send_digest

    gmail_address = os.environ.get("GMAIL_ADDRESS", "").strip()
    app_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    recipient = os.environ.get("RECIPIENT_EMAIL", gmail_address).strip()

    if not gmail_address or not app_password:
        log.error(
            "Missing credentials. Copy .env.example → .env and fill in "
            "GMAIL_ADDRESS and GMAIL_APP_PASSWORD."
        )
        sys.exit(1)

    log.info("=== AV News Digest starting (%s) ===", datetime.now().strftime("%Y-%m-%d %H:%M"))
    log.info("Scraping news sections...")
    sections = fetch_all_sections()

    total = sum(len(s["articles"]) for s in sections.values())
    log.info("Fetched %d articles across %d sections.", total, len(sections))

    log.info("Sending digest to %s...", recipient)
    send_digest(sections, gmail_address, app_password, recipient)
    log.info("=== Done ===")


def run_scheduled() -> None:
    """Run the digest on a daily schedule at 08:00 America/Los_Angeles (PST/PDT)."""
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        log.error("APScheduler not installed. Run: pip install APScheduler")
        sys.exit(1)

    scheduler = BlockingScheduler(timezone="America/Los_Angeles")
    scheduler.add_job(
        run_digest,
        CronTrigger(hour=8, minute=0, timezone="America/Los_Angeles"),
        id="av_digest",
        name="AV News Digest — 8 AM PST",
        replace_existing=True,
    )

    log.info("Scheduler started. Digest will run daily at 08:00 America/Los_Angeles.")
    log.info("Press Ctrl+C to stop.")

    # Run once immediately on start so you can verify it works
    log.info("Running digest immediately on startup...")
    run_digest()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("Scheduler stopped.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AV News Digest")
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on a daily schedule at 8 AM PST (blocking). "
             "Alternatively use setup_task.bat for Windows Task Scheduler.",
    )
    args = parser.parse_args()

    if args.schedule:
        run_scheduled()
    else:
        run_digest()
