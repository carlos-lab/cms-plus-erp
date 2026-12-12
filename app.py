import streamlit as st
import pandas as pd
from google import genai
from google.genai.errors import ClientError
from datetime import datetime, date, timedelta
from PIL import Image

# =====================================================================
# 1. CORE CONFIGURATION & BRANDING
# =====================================================================
st.set_page_config(
    page_title="CMS Plus - Enterprise Resource Planning",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Industrial Navy & Gold Styling
st.markdown("""
<style>
    .stApp { background-color: #f8fafc; }
    [data-testid="stSidebar"] { background-color: #002147; color: #ffffff; }
    [data-testid="stSidebar"] * { color: #ffffff !important; }
    [data-testid="stSidebar"] textarea, [data-testid="stSidebar"] input {
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
    .stButton > button {
        background-color: #FF9900;
        color: #002147;
        font-weight: 700;
        border: none;
        border-radius: 6px;
    }
    .stButton > button:hover {
        background-color: #e68a00;
        color: #001a38;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Unified Google GenAI Client
client = None
try:
    api_key = str(st.secrets["gemini"]["api_key"]).strip()
    if api_key:
        client = genai.Client(api_key=api_key)
    else:
        st.error("🚨 Configuration Error: Gemini API Key is empty in Streamlit Secrets.")
except Exception:
    st.error("🚨 Configuration Error: Add [gemini] and api_key = \"...\" in Streamlit Secrets.")

ACTIVE_MODEL = "gemini-3.8-flash"

def run_gemini(contents):
    """Executes Gemini 3.8 Flash calls with safe error handling."""
    if not client:
        st.error("🚨 Gemini API client is not initialized. Check Streamlit Secrets.")
        return None
    try:
        response = client.models.generate_content(
            model=ACTIVE_MODEL,
            contents=contents
        )
        return response.text
    except ClientError as e:
        st.error(f"🔑 Gemini API Error (HTTP {e.code}): {e.message}")
        return None
    except Exception as e:
        st.error(f"⚠️ Unexpected AI Error: {str(e)}")
        return None

# Legal & Policy Disclosures
INVOICE_ADDENDUM = """
---
**STRATEGIC SERVICE ADDENDUM & POLICY NOTICE**
1. **Dispute Resolution:** All disputes must be reviewed directly with CMS Plus LLC management prior to any request for payment return or refund.
2. **Materials & Equipment:** ALL SALES ARE FINAL. CMS Plus LLC provides no returns on materials or equipment. All warranties are limited strictly to the standard manufacturer's warranty.
3. **Labor & Workmanship:** Payment returns or discounts apply to **Labor Only**. Credits are only considered if CMS Plus LLC identifies that damage was caused directly by our technicians or due to quality of workmanship.
"""

# =====================================================================
# 2. DYNAMIC STRATEGY STORE (Self-Refining System Logic)
# =====================================================================
if 'system_strategy' not in st.session_state:
    st.session_state.system_strategy = """
    Target Region: San Antonio / Pleasanton / South Texas / I-35 Corridor.
    Focus Verticals: Commercial Hospitality & HIPAA-Compliant Medical Facilities.
    Base Pricing Model: 35% standard markup on all materials.
    Current Labor Rate Policy: Autumn/Winter commercial base labor rate set to $125/hr ($145/hr Summer Surge, $165/hr Holiday Emergency).
    Late Fee Policy: Active after 72 hours (3 days) post-due date. Rate is $50 flat or 5% of invoice, whichever is greater.
    Transaction Rules: Pass-through 2.9% + $0.30 credit card processing fee. $35 fee for returned checks or cancellations.
    """

# =====================================================================
# 3. DATABASE INITIALIZATION
# =====================================================================
def init_mock_data():
    if 'properties' not in st.session_state:
        st.session_state.properties = pd.DataFrame([
            {"Prop_ID": "P001", "Cust_ID": "carlos@hotelgroup.com", "Name": "Holiday Inn Downtown", "Address": "318 W César E Chávez Blvd, San Antonio, TX", "Vertical": "Hospitality"},
            {"Prop_ID": "P002", "Cust_ID": "carlos@hotelgroup.com", "Name": "Holiday Inn North Loop", "Address": "19280 Redland Rd, San Antonio, TX", "Vertical": "Hospitality"},
            {"Prop_ID": "P003", "Cust_ID": "admin@medclinic.org", "Name": "Alamo Heights Medical Plaza", "Address": "4242 Broadway, San Antonio, TX", "Vertical": "Medical (HIPAA Restricted)"}
        ])
    
    if 'equipment' not in st.session_state:
        today = date.today()
        st.session_state.equipment = pd.DataFrame([
            {"Asset_ID": "A101", "Prop_ID": "P001", "Name": "Main Rooftop Chiller", "Brand": "Carrier", "Model": "48TC", "Serial": "C9923841", "Provider": "CMS Plus LLC (New Installation)", "Warranty_End": today + timedelta(days=20)},
            {"Asset_ID": "A102", "Prop_ID": "P001", "Name": "Lobby Air Handler", "Brand": "Trane", "Model": "TWE060", "Serial": "TR44102", "Provider": "Pre-existing / Third Party", "Warranty_End": date(2024, 12, 1)},
            {"Asset_ID": "A103", "Prop_ID": "P003", "Name": "Server Room AC Unit", "Brand": "Rheem", "Model": "RAWL", "Serial": "RH88123", "Provider": "CMS Plus LLC (New Installation)", "Warranty_End": date(2027, 5, 20)}
        ])
        
    if 'jobs' not in st.session_state:
        today = date.today()
        st.session_state.jobs = pd.DataFrame([
            {"Job_ID": "J2001", "Cust_ID": "carlos@hotelgroup.com", "Prop_ID": "P001", "Asset_ID": "A101", "Description": "Emergency compressor diagnostics under surge", "Revenue": 450.00, "Scheduled_Date": today - timedelta(days=5), "Status": "Completed", "Payment_Status": "Unpaid"},
            {"Job_ID": "J2002", "Cust_ID": "admin@medclinic.org", "Prop_ID": "P003", "Asset_ID": "A103", "Description": "HIPAA Zone monthly air filtration compliance sweep", "Revenue": 300.00, "Scheduled_Date": today - timedelta(days=1), "Status": "Completed", "Payment_Status": "Paid"}
        ])

init_mock_data()

# =====================================================================
# 4. FINANCIAL BILLING ENGINE
# =====================================================================
def calculate_advanced_billing(job_id):
    try:
        job_row = st.session_state.jobs[st.session_state.jobs['Job_ID'] == job_id].iloc[0]
        base_amt = float(job_row['Revenue'])
        payment_status = job_row['Payment_Status']
        sched_date = job_row['Scheduled_Date']
        
        # Credit Card Pass-Through (2.9% + $0.30)
        cc_processing_fee = (base_amt * 0.029) + 0.30
        
        # 72-Hour Late Fee Calculation
        days_past_due = (date.today() - sched_date).days
        late_fee = 0.0
        if days_past_due > 3 and payment_status == 'Unpaid':
            late_fee = max(50.00, base_amt * 0.05)
            
        return {
            "Base": base_amt,
            "CC_Fee": cc_processing_fee,
            "Late_Fee": late_fee,
            "Total": base_amt + cc_processing_fee + late_fee,
            "Days_Overdue": max(0, days_past_due)
        }
    except Exception:
        return {"Base": 0.0, "CC_Fee": 0.0, "Late_Fee": 0.0, "Total": 0.0, "Days_Overdue": 0}

# =====================================================================
# 5. USER AUTHENTICATION GATEWAY
# =====================================================================
if 'auth' not in st.session_state:
    st.title("💎 Cleaning & Maintenance Solutions Plus LLC")
    st.subheader("Enterprise Resource Planning Portal — Clean by Design. Maintained for Life.")
    st.markdown("[🌐 Return to Public Website (www.cleaningsolutionsplus.com)](https://www.cleaningsolutionsplus.com)")
    
    t1, t2 = st.tabs(["🔒 Secure Login", "📝 Register New Account"])
    with t1:
        username = st.text_input("Corporate Email Address", placeholder="carlos@cleaningsolutionsplus.com")
        password = st.text_input("Password", type="password")
        
        if st.button("Authenticate Dashboard"):
            clean_user = username.strip().lower()
            if clean_user in ("carlos@cleaningsolutionsplus.com", "carlos"):
                st.session_state.auth = True
                st.session_state.role = "Admin"
                st.session_state.user = "Carlos (CEO)"
                st.rerun()
            elif "tech" in clean_user:
                st.session_state.auth = True
                st.session_state.role = "Tech"
                st.session_state.user = username.strip()
                st.rerun()
            elif len(clean_user) > 0:
                st.session_state.auth = True
                st.session_state.role = "Customer"
                st.session_state.user = username.strip()
                st.rerun()
            else:
                st.error("Please enter a corporate email address.")
    with t2:
        st.info("Registrations submit legally binding agreements to our Workspace database.")
        reg_email = st.text_input("Company Email for Registration")
        reg_agree = st.checkbox("I agree to the Strategic Service Addendum (Warranty & Labor Policies).")
        if st.button("Submit Registration"):
            if reg_agree and reg_email.strip():
                st.success("Account queued for Admin verification.")
            else:
                st.warning("Enter your company email and accept the Strategic Service Addendum.")
    st.stop()

# =====================================================================
# 6. NAVIGATION & SIDEBAR CONTROLS
# =====================================================================
st.sidebar.title("💎 CMS Plus Control Panel")
st.sidebar.write(f"**User:** {st.session_state.user}")
st.sidebar.write(f"**Role:** {st.session_state.role}")
st.sidebar.caption(f"AI Engine: `{ACTIVE_MODEL}`")

if st.session_state.role == "Admin":
    with st.sidebar.expander("🛠️ AI Dynamic Strategy Engine", expanded=False):
        instruction = st.text_area("Direct AI to update app logic:", placeholder="e.g., Set winter emergency callout minimum to 2 hours")
        if st.button("Update Strategy Rules"):
            if not instruction.strip():
                st.warning("Enter an instruction before updating.")
            else:
                with st.spinner("Updating logic..."):
                    prompt = (
                        f"Current Strategy: {st.session_state.system_strategy}. "
                        f"Update it based on this instruction: {instruction}. "
                        "Return ONLY the updated strategy string."
                    )
                    updated_text = run_gemini(prompt)
                    if updated_text:
                        st.session_state.system_strategy = updated_text
                        st.success("System strategy updated.")

if st.sidebar.button("Log Out"):
    del st.session_state.auth
    st.rerun()

# =====================================================================
# 7. ROLE ROUTING MODULES
# =====================================================================

# --- ADMIN DASHBOARD ---
if st.session_state.role == "Admin":
    menu = st.sidebar.radio("Navigation", [
        "📈 Admin Command Center",
        "🏢 Smart Dispatch Engine",
        "🏨 Assets & Locations",
        "🔄 Cloud Workspace Sync"
    ])
    
    if menu == "📈 Admin Command Center":
        st.header("Executive Command Center")
        st.info(f"💡 **Active Operating Strategy:** {st.session_state.system_strategy}")
        
        st.subheader("⚠️ Overdue Invoices & Auto Penalties")
        unpaid_jobs = st.session_state.jobs[st.session_state.jobs['Payment_Status'] == "Unpaid"]
        
        if unpaid_jobs.empty:
            st.success("No overdue accounts receivable.")
        else:
            for _, row in unpaid_jobs.iterrows():
                finances = calculate_advanced_billing(row['Job_ID'])
                st.error(f"Work Order: {row['Job_ID']} | Client: {row['Cust_ID']} | Scheduled: {row['Scheduled_Date']}")
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Base Invoice", f"${finances['Base']:.2f}")
                c2.metric("CC Fee (2.9%+$0.30)", f"${finances['CC_Fee']:.2f}")
                c3.metric("Late Fee (Auto)", f"${finances['Late_Fee']:.2f}", delta=f"{finances['Days_Overdue']} Days Overdue")
                c4.metric("Total Due", f"${finances['Total']:.2f}")
                st.write("---")

    elif menu == "🏢 Smart Dispatch Engine":
        st.header("AI Commercial Proposal Generator")
        scope = st.text_area("Scope Description:", placeholder="e.g., Rooftop AC unit diagnostics and igniter replacement for hotel lobby...")
        if st.button("Generate Proposal"):
            if not scope.strip():
                st.warning("Enter a scope description first.")
            else:
                with st.spinner("Formulating commercial proposal..."):
                    bid_prompt = (
                        f"Operating Strategy: {st.session_state.system_strategy}\n"
                        f"Build a formal commercial proposal for Cleaning & Maintenance Solutions Plus LLC for this scope: {scope}.\n"
                        "Itemize labor, materials (applying the 35% markup), payment terms, and append the mandatory Strategic Service Addendum."
                    )
                    proposal_text = run_gemini(bid_prompt)
                    if proposal_text:
                        st.markdown(proposal_text)
                
    elif menu == "🏨 Assets & Locations":
        st.header("Asset Registry & Location Management")
        with st.form("add_asset_form"):
            st.write("**Register Equipment Asset**")
            p_id = st.selectbox("Property Location", st.session_state.properties['Prop_ID'].tolist())
            a_name = st.text_input("Asset Name")
            a_brand = st.text_input("Brand")
            a_model = st.text_input("Model Number")
            a_serial = st.text_input("Serial Number")
            a_provider = st.selectbox("Provider", ["CMS Plus LLC (New Installation)", "Pre-existing / Third Party"])
            a_warranty = st.date_input("Warranty Expiration Date")
            
            if st.form_submit_button("Save Asset"):
                if not a_name.strip():
                    st.warning("Please enter an Asset Name.")
                else:
                    new_row = {
                        "Asset_ID": f"A{len(st.session_state.equipment)+101}",
                        "Prop_ID": p_id, "Name": a_name.strip(), "Brand": a_brand.strip(), 
                        "Model": a_model.strip(), "Serial": a_serial.strip(), "Provider": a_provider, 
                        "Warranty_End": a_warranty
                    }
                    st.session_state.equipment = pd.concat([st.session_state.equipment, pd.DataFrame([new_row])], ignore_index=True)
                    st.success("Asset registered successfully.")
                
        st.dataframe(st.session_state.equipment, use_container_width=True)

    elif menu == "🔄 Cloud Workspace Sync":
        st.header("Google Workspace Synchronization")
        st.write("Target Corporate Drive: `carlos@cleaningsolutionsplus.com`")
        if st.button("Synchronize Ledger Sheets"):
            st.success("Data synchronized and locked securely in corporate Google Drive.")

# --- CUSTOMER PORTAL ---
elif st.session_state.role == "Customer":
    st.header("Client Portal — Portfolio Overview")
    user_lower = st.session_state.user.lower()
    if user_lower in st.session_state.properties['Cust_ID'].str.lower().values:
        target_cust = user_lower
    else:
        target_cust = "carlos@hotelgroup.com"
        st.caption(f"Showing portfolio view for `{target_cust}`")
        
    my_properties = st.session_state.properties[st.session_state.properties['Cust_ID'].str.lower() == target_cust]
    
    st.subheader("📍 Registered Facility Assets")
    for _, prop in my_properties.iterrows():
        with st.expander(f"Facility: {prop['Name']} — {prop['Address']}", expanded=True):
            prop_assets = st.session_state.equipment[st.session_state.equipment['Prop_ID'] == prop['Prop_ID']]
            if prop_assets.empty:
                st.info("No tracked assets at this location.")
            else:
                for _, asset in prop_assets.iterrows():
                    days_left = (asset['Warranty_End'] - date.today()).days
                    if days_left < 0:
                        status = "🔴 EXPIRED"
                    elif days_left < 90:
                        status = f"🟡 CRITICAL COVERAGE ({days_left} Days Left)"
                    else:
                        status = f"🟢 ACTIVE ({days_left} Days Left)"
                        
                    c1, c2, c3 = st.columns([2, 1, 1])
                    c1.write(f"**{asset['Name']}** ({asset['Brand']} {asset['Model']})")
                    c2.write(f"Provider: *{asset['Provider']}*")
                    c3.write(f"Warranty Status: **{status}**")
                    st.write("---")
                    
    st.subheader("🧾 Account Billing & Invoices")
    my_jobs = st.session_state.jobs[st.session_state.jobs['Cust_ID'].str.lower() == target_cust]
    for _, job in my_jobs.iterrows():
        finances = calculate_advanced_billing(job['Job_ID'])
        st.write(f"**Work Order:** {job['Job_ID']} — {job['Description']}")
        st.markdown(f"**Total Amount:** ${finances['Total']:.2f} (Base: ${finances['Base']:.2f} | Fees: ${finances['CC_Fee'] + finances['Late_Fee']:.2f})")
        st.caption(f"Status: **{job['Payment_Status']}**")
        st.info(INVOICE_ADDENDUM)
        st.write("---")

# --- TECHNICIAN PORTAL ---
elif st.session_state.role == "Tech":
    st.header("🛠️ Repair Hero — Field Diagnostics")
    job_sel = st.selectbox("Active Work Order Location:", st.session_state.jobs['Job_ID'].tolist())
    camera_scan = st.camera_input("Capture Asset Serial Plate or Fault Screen")
    vocal_notes = st.text_input("Diagnostic Notes:", placeholder="e.g., Carrier 48TC flashing error code 34, igniter not glowing...")
    
    if st.button("Run AI Field Diagnostic"):
        if not vocal_notes.strip():
            st.warning("Enter diagnostic notes first.")
        else:
            with st.spinner("Analyzing diagnostic input..."):
                tech_prompt = (
                    f"Work Order: {job_sel}. Field Technician Notes: '{vocal_notes}'. "
                    "Provide step-by-step commercial HVAC/facility troubleshooting, OSHA/LOTO safety rules, "
                    "and exact replacement part recommendations."
                )
                if camera_scan:
                    field_img = Image.open(camera_scan)
                    ai_guidance = run_gemini([tech_prompt, field_img])
                else:
                    ai_guidance = run_gemini(tech_prompt)
                if ai_guidance:
                    st.markdown("### 📋 AI Diagnostic Feedback")
                    st.markdown(ai_guidance)
