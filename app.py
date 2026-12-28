import streamlit as st
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from automation.lead_store import init_db, add_lead, list_leads, create_campaign, list_campaigns
from automation.outreach_writer import generate_outreach
from automation.gmail_client import (
    get_authorization_url,
    exchange_authorization_code,
    create_gmail_draft,
)

st.set_page_config(page_title="Ashu Task AI 2.0", page_icon="🚀", layout="wide")
init_db()
st.title("🚀 Ashu Task AI 2.0")
st.caption("Lead research • Local AI outreach • Gmail drafts • Campaign management")


def gmail_settings():
    try:
        cfg = st.secrets["gmail"]
        return cfg["client_id"], cfg["client_secret"], cfg["redirect_uri"]
    except Exception:
        return None


def ollama_settings():
    try:
        cfg = st.secrets["ollama"]
        return (
            cfg.get("base_url", "http://localhost:11434").rstrip("/"),
            cfg.get("model", "qwen2.5:3b"),
        )
    except Exception:
        return "http://localhost:11434", "qwen2.5:3b"


def current_gmail_credentials():
    info = st.session_state.get("gmail_credentials")
    if not info:
        return None
    credentials = Credentials.from_authorized_user_info(info, ["https://www.googleapis.com/auth/gmail.compose"])
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        st.session_state.gmail_credentials = {
            "token": credentials.token,
            "refresh_token": credentials.refresh_token,
            "token_uri": credentials.token_uri,
            "client_id": credentials.client_id,
            "client_secret": credentials.client_secret,
            "scopes": list(credentials.scopes or []),
        }
    return credentials if credentials.valid else None


# Complete the Gmail OAuth callback after Google redirects back to this app.
if "code" in st.query_params and st.session_state.get("gmail_oauth_state"):
    try:
        settings = gmail_settings()
        if settings:
            creds = exchange_authorization_code(*settings, st.query_params["code"], st.session_state.gmail_oauth_state)
            st.session_state.gmail_credentials = {
                "token": creds.token,
                "refresh_token": creds.refresh_token,
                "token_uri": creds.token_uri,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "scopes": list(creds.scopes or []),
            }
            st.session_state.pop("gmail_oauth_state", None)
            st.query_params.clear()
            st.success("Gmail connected. You can now save outreach emails as drafts.")
    except Exception as exc:
        st.error(f"Gmail connection failed: {exc}")

pages = ["Overview", "Lead Finder", "Lead Database", "Outreach Writer", "Campaigns", "Settings"]
page = st.sidebar.radio("Navigation", pages)

if page == "Overview":
    leads = list_leads()
    campaigns = list_campaigns()
    a, b, c = st.columns(3)
    a.metric("Saved leads", len(leads))
    b.metric("Campaigns", len(campaigns))
    c.metric("Gmail", "Connected" if current_gmail_credentials() else "Not connected")
    st.info("Add verified leads, create personalized outreach with your local Ollama model, then save reviewed messages to Gmail Drafts.")
    st.subheader("Recent leads")
    st.dataframe(leads[:10], use_container_width=True)

elif page == "Lead Finder":
    st.subheader("Lead Finder")
    st.write("Add leads from public business sources or import a CSV. This starter does not scrape sites or guess email addresses.")
    with st.form("lead_form"):
        name = st.text_input("Company / contact name")
        website = st.text_input("Website")
        email = st.text_input("Publicly listed business email (optional)")
        source = st.text_input("Source URL")
        notes = st.text_area("Research notes")
        submitted = st.form_submit_button("Save verified lead")
    if submitted:
        if not name.strip():
            st.error("Name is required.")
        else:
            add_lead(name, website, email, source, notes)
            st.success("Lead saved.")

elif page == "Lead Database":
    st.subheader("Lead Database")
    leads = list_leads()
    if leads:
        st.dataframe(leads, use_container_width=True)
    else:
        st.info("No leads saved yet.")

elif page == "Outreach Writer":
    st.subheader("Local AI Outreach Writer")
    leads = list_leads()
    if not leads:
        st.info("Add a lead first.")
    else:
        options = {f"{x['name']} — {x.get('email') or 'no email'}": x for x in leads}
        selected = st.selectbox("Choose lead", list(options))
        lead = options[selected]
        offer = st.text_input("What are you offering?")
        context = st.text_area("Relevant context / value proposition")
        ollama_url, ollama_model = ollama_settings()
        st.caption(f"AI provider: Ollama on {ollama_url} • Model: {ollama_model}")
        if st.button("Generate AI draft", type="primary"):
            try:
                subject, body = generate_outreach(
                    lead, offer, context, ollama_url=ollama_url, model=ollama_model
                )
                st.session_state.generated_subject = subject
                st.session_state.generated_body = body
            except Exception as exc:
                st.error(f"Local AI could not generate the draft: {exc}")
                st.info("Make sure Ollama is running on this same computer and that the selected model is installed.")
        if "generated_subject" in st.session_state:
            subject = st.text_input("Email subject", key="generated_subject")
            body = st.text_area("Email body — review and edit", key="generated_body", height=260)
            st.caption("This creates a Gmail draft only. It does not send the email.")
            credentials = current_gmail_credentials()
            if not credentials:
                st.warning("Connect Gmail from Settings before saving drafts.")
            elif not lead.get("email"):
                st.warning("This lead has no verified email address. Add one in Lead Finder / Lead Database first.")
            elif st.button("Save to Gmail Drafts"):
                try:
                    create_gmail_draft(credentials, lead["email"], subject, body)
                    st.success("Draft saved in Gmail.")
                    st.link_button("Open Gmail Drafts", "https://mail.google.com/mail/u/0/#drafts")
                except Exception as exc:
                    st.error(f"Could not create Gmail draft: {exc}")

elif page == "Campaigns":
    st.subheader("Campaign Manager")
    with st.form("campaign_form"):
        title = st.text_input("Campaign name")
        description = st.text_area("Goal / audience")
        create = st.form_submit_button("Create campaign")
    if create:
        if title.strip():
            create_campaign(title, description)
            st.success("Campaign created.")
        else:
            st.error("Campaign name is required.")
    st.dataframe(list_campaigns(), use_container_width=True)

else:
    st.subheader("Settings & integrations")
    st.markdown("### Local AI — Ollama")
    ollama_url, ollama_model = ollama_settings()
    st.success(f"Configured provider: Ollama • {ollama_model}")
    st.write("The local app uses Ollama running on this same Windows computer. No AI API key or paid AI plan is required.")
    st.code('ollama run qwen2.5:3b\nollama list', language="bash")
    st.caption(f"Ollama API address: {ollama_url}")
    st.warning("Important: localhost means the computer running this Streamlit app. On Streamlit Cloud, localhost is the cloud server, not your PC. Run this app locally on Windows to use your PC's Ollama.")

    st.markdown("### Gmail")
    settings = gmail_settings()
    credentials = current_gmail_credentials()
    if credentials:
        st.success("Gmail is connected for draft creation.")
        if st.button("Disconnect Gmail from this app"):
            st.session_state.pop("gmail_credentials", None)
            st.rerun()
    elif not settings:
        st.warning("Gmail OAuth credentials are not configured in Streamlit secrets yet.")
    else:
        st.write("Connect your Gmail account. Google will ask you to authorize draft creation.")
        if st.button("Connect Gmail", type="primary"):
            try:
                url, state = get_authorization_url(*settings)
                st.session_state.gmail_oauth_state = state
                st.link_button("Continue to Google", url)
            except Exception as exc:
                st.error(f"Could not start Gmail OAuth: {exc}")

    st.markdown("### Optional Ollama configuration")
    st.code('[ollama]\nbase_url = "http://localhost:11434"\nmodel = "qwen2.5:3b"', language="toml")
    st.caption("Never paste secrets into chat or commit them to GitHub. Gmail permission is limited to creating drafts; this app does not send mail.")
