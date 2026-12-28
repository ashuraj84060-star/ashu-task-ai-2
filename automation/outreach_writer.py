"""Local Ollama-powered outreach generation. No paid AI API is used."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def generate_outreach(lead, offer, context="", ollama_url="http://localhost:11434", model="qwen2.5:3b"):
    """Generate an outreach email using an Ollama model running on this computer."""
    company = lead.get("name", "your team")
    prompt = f"""Write a concise, professional, personalized business outreach email.
Use only the facts below. Do not invent research, results, relationships, or promises.
Write naturally in English unless the offer or context is primarily in another language.
Company/contact: {company}
Website: {lead.get('website') or 'Not provided'}
Verified public email: {lead.get('email') or 'Not provided'}
Offer: {offer.strip() or 'Not specified'}
Relevant context/value proposition: {context.strip() or 'Not provided'}

Return exactly this format:
SUBJECT: one subject line
BODY:
email body ending with [Your name]"""

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You write honest, respectful business outreach. Never fabricate facts."},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "options": {"temperature": 0.5},
    }
    request = Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(
            f"Cannot reach Ollama at {ollama_url}. Run 'ollama list' in Windows CMD and keep Ollama running. Details: {exc}"
        ) from exc

    text = (result.get("message") or {}).get("content", "").strip()
    if not text:
        raise RuntimeError("Ollama returned an empty response. Please try generating again.")

    subject = f"An idea for {company}"
    body = text
    if "SUBJECT:" in text and "BODY:" in text:
        after_subject = text.split("SUBJECT:", 1)[1]
        subject_part, body_part = after_subject.split("BODY:", 1)
        subject = subject_part.strip().splitlines()[0].strip()
        body = body_part.strip()
    return subject, body
