import asyncio
import html
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.config import settings

logger = logging.getLogger(__name__)


async def send_roast_email(to_email: str, roast_content: str, github_url: str) -> bool:
    for attempt in range(3):
        try:
            msg = _build_message(to_email, "🔥 Your Code Has Been Roasted", _build_roast_html(roast_content, github_url))
            await aiosmtplib.send(
                msg,
                hostname=settings.SMTP_HOST,
                port=settings.SMTP_PORT,
                username=settings.SMTP_USER,
                password=settings.SMTP_PASSWORD,
                start_tls=True,
            )
            logger.info("Roast email sent to %s", to_email)
            return True
        except Exception as e:
            logger.warning("Email attempt %d failed for %s: %s", attempt + 1, to_email, e)
            if attempt < 2:
                await asyncio.sleep(2 ** attempt)
    logger.error("All email attempts failed for %s", to_email)
    return False


async def send_welcome_email(to_email: str, full_name: str | None) -> None:
    name = html.escape(full_name or "Coder")
    body = f"<h1>Welcome {name}!</h1><p>Ready to get your code roasted? Submit your GitHub repo and prepare yourself.</p>"
    try:
        msg = _build_message(to_email, "Welcome to AI Assignment Roaster 🔥", body)
        await aiosmtplib.send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
    except Exception as e:
        logger.error("Welcome email failed for %s: %s", to_email, e)


def _build_message(to_email: str, subject: str, html_body: str) -> MIMEMultipart:
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = settings.FROM_EMAIL or settings.SMTP_USER
    msg["To"] = to_email
    msg.attach(MIMEText(html_body, "html"))
    return msg


def _build_roast_html(roast_content: str, github_url: str) -> str:
    safe_content = html.escape(roast_content).replace("\n", "<br>")
    safe_url = html.escape(github_url)
    return f"""
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background: #f9f9f9;">
  <div style="background: linear-gradient(135deg, #9333ea, #ec4899); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
    <h1 style="color: white; margin: 0; font-size: 2em;">🔥 Your Code Has Been Roasted</h1>
    <p style="color: rgba(255,255,255,0.9); margin-top: 8px;">GitHub: <a href="{safe_url}" style="color: white;">{safe_url}</a></p>
  </div>
  <div style="background: white; padding: 30px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
    <div style="background: #fef3c7; border-left: 4px solid #f59e0b; padding: 16px; border-radius: 8px; margin-bottom: 20px;">
      <p style="margin: 0; color: #92400e; font-size: 0.85em;">⚠️ Warning: This roast may contain traces of brutal honesty. Reader discretion advised.</p>
    </div>
    <div style="line-height: 1.8; color: #374151; font-size: 1em;">
      {safe_content}
    </div>
    <hr style="margin: 24px 0; border: none; border-top: 1px solid #e5e7eb;">
    <p style="color: #9ca3af; font-size: 0.85em; text-align: center;">
      Sent by AI Assignment Roaster 🔥 · <a href="{settings.FRONTEND_URL}" style="color: #9333ea;">Submit another</a>
    </p>
  </div>
</body>
</html>
"""
