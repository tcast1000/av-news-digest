# AV News Digest

A daily autonomous vehicle news scraper that emails a formatted HTML digest every morning at 8 AM PST.

## Sections

- **Trending: Autonomous Vehicles** — broad AV/self-driving news across politics, tech, and global events
- **Waymo (Alphabet / Google)**
- **Tesla** — FSD, Autopilot, robotaxi
- **Zoox (Amazon)**
- **China — AV Industry** — Baidu Apollo, WeRide, Pony.ai, DiDi, and more
- **NVIDIA** — DRIVE platform, AV chip partnerships
- **Nuro + Uber + Lucid**

## Setup

### 1. Clone and install dependencies

```bash
git clone https://github.com/tcast1000/av-news-digest.git
cd av-news-digest
pip install -r requirements.txt
```

### 2. Create a Gmail App Password

1. Go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)
2. Sign in and create an App Password for "Mail" / "Windows Computer"
3. Copy the 16-character password

### 3. Configure credentials

```bash
cp .env.example .env
```

Edit `.env`:

```
GMAIL_ADDRESS=tcast10@gmail.com
GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
RECIPIENT_EMAIL=tcast10@gmail.com
```

### 4. Test it

```bash
python main.py
```

This sends one digest immediately. Check your inbox.

## Scheduling

### Option A — Windows Task Scheduler (recommended)

Run the setup script **as Administrator** once:

```
setup_task.bat
```

This creates a daily Task Scheduler job at 08:00. Set your system timezone to **Pacific Time** for exact 8 AM PST delivery.

Useful commands:
```bash
schtasks /query /tn "AV_News_Digest"   # check status
schtasks /run /tn "AV_News_Digest"     # run now
schtasks /delete /tn "AV_News_Digest" /f  # remove
```

### Option B — APScheduler (blocking process)

```bash
python main.py --schedule
```

Keeps Python running; sends at 08:00 America/Los_Angeles daily and once on startup. Best for a server or always-on machine.

## Customization

- **Add/remove sections**: edit `config.py`
- **Change article count**: adjust `ARTICLES_PER_SECTION` in `config.py`
- **Change schedule time**: edit `/st 08:00` in `setup_task.bat` or the `CronTrigger(hour=8)` in `main.py`

## How it works

1. Queries Google News RSS for each section (no API key required)
2. Parses headlines, summaries, and links via `feedparser`
3. Renders a styled HTML email
4. Sends via Gmail SMTP with your App Password

## License

MIT
