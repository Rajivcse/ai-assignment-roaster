import logging
from datetime import datetime, timezone
from openai import OpenAI
from sqlalchemy.orm import Session
from app.config import settings
from app.models.roast import Roast

logger = logging.getLogger(__name__)

ROAST_SYSTEM_PROMPT = """You are a savage but brilliant senior developer who specializes in roasting student code.
Your roasts are:
- Specific: you call out ACTUAL issues in the code (variable names, logic errors, missing error handling, etc.)
- Funny: you use humor, sarcasm, and pop culture references
- Educational: despite the roasting, you sneak in real advice
- Concise: keep it under 400 words

End EVERY roast with one genuine piece of advice prefixed with "🔥 Real Talk:"
"""

ROAST_USER_TEMPLATE = """Roast this GitHub assignment submission. Be brutal but fair.

GitHub URL: {github_url}

Code Contents:
{code_contents}

Give this student the roast they deserve. Remember: be specific about their actual code, not generic."""


async def generate_roast(db: Session, submission_id: int, github_url: str, code_contents: str) -> Roast:
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    model = "gpt-4o"

    response = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": ROAST_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": ROAST_USER_TEMPLATE.format(
                    github_url=github_url,
                    code_contents=code_contents[:8000],
                ),
            },
        ],
    )

    roast_content = response.choices[0].message.content or ""
    tokens_used = response.usage.total_tokens if response.usage else 0

    roast = Roast(
        submission_id=submission_id,
        content=roast_content,
        model_used=model,
        tokens_used=tokens_used,
        generated_at=datetime.now(timezone.utc),
    )
    db.add(roast)
    db.commit()
    db.refresh(roast)
    logger.info("Roast generated for submission %s (%d tokens)", submission_id, tokens_used)
    return roast
