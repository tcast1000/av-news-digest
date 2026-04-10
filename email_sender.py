"""
Email sender: builds an HTML digest and sends it via Gmail SMTP.
Requires a Gmail App Password (not your regular account password).
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# HTML template helpers
# ---------------------------------------------------------------------------

_HTML_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>AV News Digest</title>
<style>
  body {{ margin:0; padding:0; background:#f0f2f5; font-family:'Segoe UI',Arial,sans-serif; color:#1a1a2e; }}
  .wrapper {{ max-width:680px; margin:24px auto; background:#fff; border-radius:12px; overflow:hidden; box-shadow:0 4px 24px rgba(0,0,0,.10); }}
  .header {{ background:linear-gradient(135deg,#1a1a2e 0%,#16213e 60%,#0f3460 100%); padding:36px 32px 28px; }}
  .header h1 {{ margin:0 0 6px; color:#e0e7ff; font-size:26px; letter-spacing:.5px; }}
  .header p  {{ margin:0; color:#a5b4fc; font-size:14px; }}
  .section {{ border-left:5px solid {color}; margin:20px 24px; border-radius:0 8px 8px 0; background:#fafbff; overflow:hidden; }}
  .section-header {{ background:{color}; padding:12px 18px; }}
  .section-header h2 {{ margin:0; color:#fff; font-size:16px; font-weight:700; letter-spacing:.3px; }}
  .article {{ padding:14px 18px; border-bottom:1px solid #e8eaf0; }}
  .article:last-child {{ border-bottom:none; }}
  .article a {{ color:#0f3460; font-weight:600; font-size:14px; text-decoration:none; line-height:1.4; }}
  .article a:hover {{ text-decoration:underline; }}
  .article .meta {{ font-size:11px; color:#888; margin:3px 0 6px; }}
  .article .summary {{ font-size:13px; color:#444; line-height:1.55; margin:0; }}
  .no-articles {{ padding:14px 18px; font-size:13px; color:#888; font-style:italic; }}
  .footer {{ background:#f0f2f5; padding:18px 32px; text-align:center; font-size:11px; color:#999; border-top:1px solid #e0e0e0; }}
  .pill {{ display:inline-block; background:rgba(255,255,255,.20); color:#fff; border-radius:20px; padding:2px 10px; font-size:11px; margin-left:8px; vertical-align:middle; }}
</style>
</head>
<body>
<div class="wrapper">
  <div class="header">
    <h1>&#9889; Autonomous Vehicle News Digest</h1>
    <p>{date} &nbsp;|&nbsp; Your daily AV intelligence briefing</p>
  </div>
"""

_HTML_FOOT = """
  <div class="footer">
    Automated digest &bull; Powered by Google News RSS &bull; {date}<br/>
    Sent from tcast10@gmail.com to tcast10@gmail.com
  </div>
</div>
</body>
</html>"""

_SECTION_TMPL = """
  <div class="section" style="border-left-color:{color};">
    <div class="section-header" style="background:{color};">
      <h2>{label} <span class="pill">{count} articles</span></h2>
    </div>
    {articles_html}
  </div>
"""

_ARTICLE_TMPL = """
    <div class="article">
      <a href="{link}" target="_blank">{title}</a>
      <div class="meta">{published}</div>
      <p class="summary">{summary}</p>
    </div>
"""


def _build_html(sections: dict, date_str: str) -> str:
    body_parts = [_HTML_HEAD.format(date=date_str)]

    for section_data in sections.values():
        articles = section_data["articles"]
        if articles:
            articles_html = "".join(
                _ARTICLE_TMPL.format(
                    link=a["link"],
                    title=_esc(a["title"]),
                    published=_esc(a.get("published", "")),
                    summary=_esc(a.get("summary", "")),
                )
                for a in articles
            )
        else:
            articles_html = '<div class="no-articles">No recent articles found.</div>'

        body_parts.append(
            _SECTION_TMPL.format(
                color=section_data["color"],
                label=_esc(section_data["label"]),
                count=len(articles),
                articles_html=articles_html,
            )
        )

    body_parts.append(_HTML_FOOT.format(date=date_str))
    return "".join(body_parts)


def _esc(text: str) -> str:
    """Minimal HTML escaping."""
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
    )


# ---------------------------------------------------------------------------
# Send
# ---------------------------------------------------------------------------

def send_digest(sections: dict, gmail_address: str, app_password: str, recipient: str) -> None:
    """Build the HTML email and send it via Gmail SMTP."""
    date_str = datetime.now().strftime("%A, %B %d, %Y")
    subject = f"AV News Digest — {date_str}"

    html_body = _build_html(sections, date_str)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"AV News Digest <{gmail_address}>"
    msg["To"] = recipient

    # Plain-text fallback
    plain_lines = [f"AV News Digest — {date_str}\n"]
    for section_data in sections.values():
        plain_lines.append(f"\n{'='*60}\n{section_data['label']}\n{'='*60}")
        for art in section_data["articles"]:
            plain_lines.append(f"  • {art['title']}\n    {art['link']}")
    plain_body = "\n".join(plain_lines)

    msg.attach(MIMEText(plain_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    log.info("Connecting to Gmail SMTP...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_address, app_password)
        smtp.sendmail(gmail_address, recipient, msg.as_string())
    log.info("Digest sent to %s", recipient)
