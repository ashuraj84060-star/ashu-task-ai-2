# Ashu Task AI 2.0

A fresh Streamlit starter for lead research, lead storage, outreach drafting, and campaign management.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Included

- Streamlit dashboard with Overview, Lead Finder, Lead Database, Outreach Writer, Campaigns, and Settings.
- SQLite persistence for leads and campaigns.
- Outreach draft generator with a safe fallback.
- Gmail client interface that refuses sending without explicit approval.
- Basic tests.

## Integrations still requiring setup

- Gmail OAuth credentials and token storage.
- An LLM API key/provider for richer personalized writing.
- A compliant public-data lead research provider/API.
- GitHub repository and Actions secrets for scheduled jobs.
- Streamlit hosting configuration.

Never commit `.streamlit/secrets.toml`, OAuth tokens, or API keys. Do not send outreach without reviewing and explicitly approving each message.
