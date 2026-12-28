"""AI-powered outreach generation with a safe offline fallback."""

def generate_outreach(lead, offer, context="", api_key=None, model="gpt-4o-mini"):
    """Generate a personalized email; use a deterministic fallback without an API key."""
    company = lead.get("name", "your team")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            prompt = f"""Write a concise, professional, personalized cold outreach email.
Use only the facts below. Do not invent research, results, relationships, or promises.
Company/contact: {company}
Website: {lead.get('website') or 'Not provided'}
Verified public email: {lead.get('email') or 'Not provided'}
Offer: {offer.strip() or 'Not specified'}
Relevant context/value proposition: {context.strip() or 'Not provided'}
Return exactly two sections:
SUBJECT: <subject line>
BODY:
<email body, ending with [Your name]>"""
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You write honest, respectful business outreach. Never fabricate facts."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.6,
                max_tokens=500,
            )
            text = response.choices[0].message.content or ""
            subject = "An idea for your team"
            body = text.strip()
            if "SUBJECT:" in text and "BODY:" in text:
                after_subject = text.split("SUBJECT:", 1)[1]
                subject_part, body_part = after_subject.split("BODY:", 1)
                subject = subject_part.strip().splitlines()[0].strip()
                body = body_part.strip()
            return subject, body
        except Exception as exc:
            raise RuntimeError(f"AI generation failed: {exc}") from exc

    subject = f"An idea for {company}"
    body = f"""Hi {company} team,

I came across your business and wanted to reach out with a relevant idea.

{context.strip() or "I believe there may be an opportunity to support your team's goals."}

{offer.strip() or "I'd be happy to share a few details if this is relevant."}

Would you be open to a brief conversation?

Best,
[Your name]"""
    return subject, body
