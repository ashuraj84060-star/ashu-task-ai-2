"""Gmail OAuth helpers. This app creates drafts only; it never sends mail."""

from email.mime.text import MIMEText
import base64


def build_oauth_flow(client_id, client_secret, redirect_uri, state=None):
    from google_auth_oauthlib.flow import Flow
    config = {
        "web": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [redirect_uri],
        }
    }
    flow = Flow.from_client_config(
        config,
        scopes=["https://www.googleapis.com/auth/gmail.compose"],
        state=state,
    )
    flow.redirect_uri = redirect_uri
    return flow


def get_authorization_url(client_id, client_secret, redirect_uri):
    flow = build_oauth_flow(client_id, client_secret, redirect_uri)
    url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return url, state


def exchange_authorization_code(client_id, client_secret, redirect_uri, code, state):
    flow = build_oauth_flow(client_id, client_secret, redirect_uri, state=state)
    flow.fetch_token(code=code)
    return flow.credentials


def create_gmail_draft(credentials, recipient, subject, body):
    from googleapiclient.discovery import build
    message = MIMEText(body, "plain", "utf-8")
    message["to"] = recipient
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
    service = build("gmail", "v1", credentials=credentials, cache_discovery=False)
    result = service.users().drafts().create(
        userId="me", body={"message": {"raw": raw}}
    ).execute()
    return result
