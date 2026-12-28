"""Gmail OAuth adapter placeholder.

Set up OAuth credentials and token storage before enabling this integration.
Do not place credentials in source control.
"""

class GmailClient:
    def __init__(self, credentials=None):
        self.credentials = credentials

    def create_draft(self, recipient: str, subject: str, body: str):
        if not self.credentials:
            raise RuntimeError("Gmail OAuth is not configured.")
        raise NotImplementedError("Complete Gmail OAuth setup before creating drafts.")

    def send_approved(self, recipient: str, subject: str, body: str, approved: bool = False):
        if approved is not True:
            raise PermissionError("Explicit user approval is required before sending.")
        if not self.credentials:
            raise RuntimeError("Gmail OAuth is not configured.")
        raise NotImplementedError("Sending is disabled until OAuth and approval workflow are implemented.")
