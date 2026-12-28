def generate_outreach(lead, offer, context=""):
    """Safe deterministic fallback; connect an LLM provider for richer drafts."""
    company = lead.get("name", "your team")
    subject = f"An idea for {company}"
    body = f"""Hi {company} team,

I came across your business and wanted to reach out with a relevant idea.

{context.strip() or "I believe there may be an opportunity to support your team's goals."}

{offer.strip() or "I'd be happy to share a few details if this is relevant."}

Would you be open to a brief conversation?

Best,
[Your name]"""
    return subject, body
