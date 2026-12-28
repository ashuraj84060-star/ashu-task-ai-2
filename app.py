import streamlit as st
from automation.lead_store import init_db, add_lead, list_leads, create_campaign, list_campaigns
from automation.outreach_writer import generate_outreach

st.set_page_config(page_title="Ashu Task AI 2.0", page_icon="🚀", layout="wide")
init_db()
st.title("🚀 Ashu Task AI 2.0")
st.caption("Lead research • Outreach drafts • Campaign management")

pages = ["Overview", "Lead Finder", "Lead Database", "Outreach Writer", "Campaigns", "Settings"]
page = st.sidebar.radio("Navigation", pages)

if page == "Overview":
    leads = list_leads()
    campaigns = list_campaigns()
    a, b, c = st.columns(3)
    a.metric("Saved leads", len(leads))
    b.metric("Campaigns", len(campaigns))
    c.metric("Email sending", "Approval required")
    st.info("Start by adding verified leads, then create personalized outreach drafts.")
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
    st.subheader("AI Outreach Writer")
    leads = list_leads()
    if not leads:
        st.info("Add a lead first.")
    else:
        options = {f"{x['name']} — {x.get('email') or 'no email'}": x for x in leads}
        selected = st.selectbox("Choose lead", list(options))
        lead = options[selected]
        offer = st.text_input("What are you offering?")
        context = st.text_area("Relevant context / value proposition")
        if st.button("Generate draft"):
            subject, body = generate_outreach(lead, offer, context)
            st.text_input("Subject", value=subject)
            st.text_area("Email body", value=body, height=260)
            st.warning("Draft only. Sending is not enabled until Gmail OAuth is configured and you explicitly approve each send.")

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
    st.markdown("""
- Configure secrets in `.streamlit/secrets.toml` (never commit this file).
- Gmail integration requires OAuth credentials and explicit send approval.
- AI generation can be enabled by adding an API key in Streamlit secrets.
- Scheduled research can be configured through GitHub Actions after deployment.
""")
    st.code("OPENAI_API_KEY = 'your-key'\n[GMAIL]\nCLIENT_ID = '...'\nCLIENT_SECRET = '...' ", language="toml")
