from .gmail_client import GmailClient

def send_email(client: GmailClient, recipient: str, subject: str, body: str, approved=False):
    """Never send unless the caller explicitly passes approved=True."""
    return client.send_approved(recipient, subject, body, approved=approved)
