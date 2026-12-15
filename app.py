import streamlit as st
import pandas as pd
from google import genai
from google.genai import types
from google.genai.errors import ClientError
from datetime import datetime, date, timedelta
from PIL import Image

# =====================================================================
# 1. CORE CONFIGURATION & OPTION D STEALTH BRANDING
# =====================================================================
st.set_page_config(
    page_title="CMS Plus App | Enterprise Operations & Forms",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

OPTION_D_LOGO_SVG = """
<svg width="290" height="78" viewBox="0 0 360 96" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M18 10H102L90 64C87 77 73 86 56 91C40 86 28 77 31 64L42 10" fill="#1E293B" stroke="#2563EB" stroke-width="4"/>
  <path d="M64 10H102L90 64C87 77 73 86 56 91V10H64Z" fill="#2563EB"/>
  <text x="8" y="58" fill="#FFFFFF" stroke="#0F172A" stroke-width="4" paint-order="stroke" font-family="Arial Black, Impact, sans-serif" font-style="italic" font-weight="900" font-size="38" letter-spacing="1">CMS</text>
  <rect x="105" y="24" width="10" height="32" rx="2" fill="#06B6D4" stroke="#0F172A" stroke-width="2"/>
  <rect x="94" y="35" width="32" height="10" rx="2" fill="#06B6D4" stroke="#0F172A" stroke-width="2"/>
  <text x="142" y="48" fill="#F8FAFC" font-family="Arial Black, Impact, sans-serif" font-style="italic" font-weight="900" font-size="30" letter-spacing="2">CMS <tspan fill="#22D3EE">PLUS</tspan></text>
  <rect x="142" y="55" width="120" height="4" rx="2" fill="#2563EB"/>
  <rect x="262" y="55" width="60" height="4" rx="2" fill="#06B6D4"/>
  <text x="142" y="73" fill="#CBD5E1" font-family="Arial, Helvetica, sans-serif" font-weight="800" font-size="9.5" letter-spacing="1.6">CLEAN BY DESIGN • MAINTAINED FOR LIFE</text>
</svg>
"""

OPTION_D_DARK_HEADER_SVG = """
<div style="background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%); border: 1px solid rgba(6, 182, 212, 0.45); border-left: 6px solid #2563EB; border-radius: 12px; padding: 16px 22px; margin-bottom: 16px; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;">
  <div style="display: flex; align-items: center; gap: 14px;">
    <svg width="78" height="60" viewBox="0 0 110 82" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M22 6H86L76 52C73.5 63.5 61 72 46 76C32 72 22 63.5 24.5 52L34 6" fill="#1E293B" stroke="#FFFFFF" stroke-width="3.5"/>
      <path d="M55 6H86L76 52C73.5 63.5 61 72 46 76V6H55Z" fill="#2563EB"/>
      <text x="12" y="47" fill="#FFFFFF" stroke="#0F172A" stroke-width="3" paint-order="stroke" font-family="Arial Black, Impact, sans-serif" font-style="italic" font-weight="900" font-size="30">CMS</text>
      <path d="M89 20H96V28H104V35H96V43H89V35H81V28H89V20Z" fill="#06B6D4" stroke="#0F172A" stroke-width="2.5"/>
    </svg>
    <div>
      <div style="font-family: 'Arial Black', sans-serif; font-style: italic; font-size: 22px; color: #FFFFFF; letter-spacing: 1.5px; line-height: 1.1;">
        CMS <span style="color: #22D3EE;">PLUS</span> <span style="font-size: 12px; font-style: normal; color: #94A3B8; font-weight: 700;">LLC</span>
      </div>
      <div style="height: 3px; width: 180px; background: linear-gradient(90deg, #2563EB 65%, #06B6D4 35%); margin: 5px 0; border-radius: 2px;"></div>
      <div style="font-size: 10px; font-weight: 800; letter-spacing: 2px; color: #CBD5E1; text-transform: uppercase;">
        CLEAN BY DESIGN • MAINTAINED FOR LIFE
      </div>
    </div>
  </div>
  <div style="text-align: right; color: #CBD5E1; font-size: 11px; line-height: 1.5;">
    <strong style="color: #22D3EE;">Cleaning &amp; Maintenance Solutions Plus LLC</strong><br>
    San Antonio • Pleasanton • South Texas Industrial Corridor<br>
    www.cleaningsolutionsplus.com • erp.cleaningsolutionsplus.com
  </div>
</div>
"""

LEGAL_LITERATURE_FULL = """
**MANDATORY LEGAL TERMS, CONDITIONS & TEXAS COMPLIANCE DISCLOSURES (CMS PLUS LLC)**
1. **Binding Scope & Change Orders:** This document governs commercial/industrial cleaning and facility support services provided by **Cleaning & Maintenance Solutions Plus LLC ("CMS Plus")**. Any hidden site conditions, structural anomalies, or client-requested additions beyond the itemized scope require a written Change Order signed prior to execution.
2. **Materials, Parts & Equipment — ALL SALES ARE FINAL:** All materials, consumables, replacement components, and equipment supplied by CMS Plus are **FINAL SALE** upon order/delivery. No returns, exchanges, or refunds are permitted on materials or equipment. Warranties on parts/equipment are limited strictly to the original manufacturer's warranty.
3. **Labor & Workmanship Guarantee:** Payment adjustments, credits, or returns apply to **Labor Only** and are considered solely if CMS Plus management verifies direct damage caused by CMS Plus personnel or defective workmanship reported within 7 calendar days of service completion.
4. **Dispute Resolution & Payment Terms:** All billing or scope disputes must be submitted in writing to CMS Plus LLC management for formal review prior to any payment withholding, chargeback, or return request. Standard invoices are **Net 3 Days** unless otherwise specified; a **$50.00 flat fee or 5.0% late penalty (whichever is greater)** applies automatically after 72 hours past due. Credit card settlements carry a **2.9% + $0.30** processing pass-through; returned checks or late cancellations (<24 hrs) incur a **$35.00** administrative fee.
5. **Service Window Labor Rate Schedule:** Standard Business Hours (Mon–Fri, 7:00 AM–6:00 PM) are billed at **$125.00/hr** (Commercial) or **$145.00/hr** (Industrial / Mission-Critical Data Center); After-Hours Service (Mon–Fri, 6:00 PM–7:00 AM) is billed at **$165.00/hr**; Weekend & Holiday Emergency Service (Sat–Sun & Holidays) is billed at **$185.00/hr**.
6. **Texas Trade & Regulatory Scope Disclosure:** Integrated mechanical, electrical control, lighting, plumbing maintenance, and building envelope repairs are performed as commercial facility maintenance and component-level troubleshooting in alignment with NEC, IPC, and OSHA 1910.147 / NFPA 70E standards. Any capital installations requiring municipal permitting under **TDLR** (Texas Dept. of Licensing & Regulation) or **TSBPE** (Texas State Board of Plumbing Examiners) are coordinated with an authorized Texas Master of Record.
7. **Limitation of Liability & Indemnification:** Client agrees to provide safe site access, accurate hazard disclosures (including HIPAA, ESD, or LOTO isolation points), and hold CMS Plus harmless from pre-existing structural, roof, or mechanical defects not directly caused by CMS Plus negligence.
"""

st.markdown("""
<style>
    /* Option D Stealth Sidebar: Matte Charcoal + Electric Cobalt & Cyan */
    [data-testid="stSidebar"] {
        background-color: #1E293B;
        color: #F8FAFC;
        border-right: 1px solid rgba(6, 182, 212, 0.35);
    }
    [data-testid="stSidebar"] * {
        color: #F8FAFC !important;
    }
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] input {
        color: #0F172A !important;
        background-color: #F8FAFC !important;
        border-radius: 6px !important;
    }

    /* Electric Cobalt Action Buttons with Cyan Accent */
    .stButton > button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border: 1px solid rgba(6, 182, 212, 0.5) !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.1rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background-color: #1D4ED8 !important;
        border-color: #22D3EE !important;
    }

    /* Clean Metric Cards Across Light & Dark Themes */
    [data-testid="stMetric"] {
        background-color: rgba(30, 41, 59, 0.05);
        border: 1px solid rgba(37, 99, 235, 0.25);
        padding: 14px 16px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================================
# 2. HIGH-SPEED MULTI-TIER GEMINI AI ENGINE (CACHED + AUTO-FALLBACK)
# =====================================================================
FAST_MODEL = "gemini-3.5-flash-lite"
REASONING_MODEL = "gemini-4-hydrogen"
FALLBACK_MODELS = ["gemini-4-hydrogen", "gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-2.5-flash-lite"]

@st.cache_resource(show_spinner=False)
def get_gemini_client():
    api_key = ""
    try:
        if "gemini" in st.secrets and "api_key" in st.secrets["gemini"]:
            api_key = str(st.secrets["gemini"]["api_key"]).strip()
        elif "GEMINI_API_KEY" in st.secrets:
            api_key = str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    if not api_key:
        return None
    return genai.Client(api_key=api_key)

client = get_gemini_client()

def _build_model_chain(preferred_model: str):
    chain = [preferred_model]
    for m in FALLBACK_MODELS:
        if m not in chain:
            chain.append(m)
    return chain

@st.cache_data(ttl=3600, show_spinner=False)
def _cached_text_generation(prompt: str, system_instruction: str, preferred_model: str):
    c = get_gemini_client()
    if not c:
        return None, "missing_key", ""
    last_err = ""
    for model_id in _build_model_chain(preferred_model):
        try:
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
            )
            response = c.models.generate_content(
                model=model_id,
                contents=prompt,
                config=config,
            )
            if response and response.text:
                return response.text, None, model_id
        except ClientError as e:
            last_err = f"HTTP {e.code}: {e.message}"
            if e.code in (400, 404, 429, 503):
                continue
            return None, last_err, model_id
        except Exception as e:
            last_err = str(e)
            continue
    return None, last_err or "All fallback models unavailable.", preferred_model

def run_gemini(contents, task_type: str = "reasoning", system_instruction: str = ""):
    if not client:
        st.error('🚨 Gemini API Key missing. Add `[gemini]` and `api_key = "..."` in Streamlit Secrets.')
        return None

    sys_inst = system_instruction or (
        "You are the Lead Reliability & Facilities Engineering AI for Cleaning & Maintenance Solutions Plus LLC (CMS Plus), "
        "operating across San Antonio, Pleasanton, and South Texas. Ground all recommendations in automotive Lean manufacturing "
        "(5S, TPM, Poka-Yoke, Kaizen 5-Whys), OSHA 1910.147 LOTO, NFPA 70E, NEC/IPC compliance, and manufacturer OEM specifications."
    )
    preferred = FAST_MODEL if task_type == "fast" else REASONING_MODEL

    if isinstance(contents, str):
        text, err, used_model = _cached_text_generation(contents, sys_inst, preferred)
        if text:
            st.session_state.last_active_model = used_model
            return text
        st.error(f"⚠️ AI Service Notice ({err}).")
        return None

    last_err = ""
    for model_id in _build_model_chain(preferred):
        try:
            config = types.GenerateContentConfig(
                system_instruction=sys_inst,
                temperature=0.3,
            )
            response = client.models.generate_content(
                model=model_id,
                contents=contents,
                config=config,
            )
            if response and response.text:
                st.session_state.last_active_model = model_id
                return response.text
        except ClientError as e:
            last_err = f"HTTP {e.code}: {e.message}"
            if e.code in (400, 404, 429, 503):
                continue
            st.error(f"🔑 Gemini API Error ({last_err})")
            return None
        except Exception as e:
            last_err = str(e)
            continue

    st.error(f"⚠️ Multimodal AI Diagnostic failed ({last_err}).")
    return None

# =====================================================================
# 3. HELPER: BRANDED DOCUMENT BANNER, ATTACHMENTS & LEGAL FOOTER
# =====================================================================
def render_branded_form_header(doc_category: str, doc_id: str, status_badge: str = "ACTIVE"):
    st.markdown(OPTION_D_DARK_HEADER_SVG, unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1, 1])
    c1.markdown(f"### 📄 {doc_category}")
    c2.markdown(f"**Document ID:** `{doc_id}`")
    c3.markdown(f"**Status:** `{status_badge}`")

def store_uploaded_attachments(uploaded_files, record_key: str):
    if 'attachments_vault' not in st.session_state:
        st.session_state.attachments_vault = {}
    if record_key not in st.session_state.attachments_vault:
        st.session_state.attachments_vault[record_key] = []
    if uploaded_files:
        existing_names = {item["name"] for item in st.session_state.attachments_vault[record_key]}
        for uf in uploaded_files:
            if uf.name not in existing_names:
                st.session_state.attachments_vault[record_key].append({
                    "name": uf.name,
                    "type": uf.type or "application/octet-stream",
                    "size_kb": round(uf.size / 1024, 1),
                    "bytes": uf.getvalue(),
                    "uploaded_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })

def render_attachments_gallery(record_key: str, title: str = "📎 Attached Site Photos, Videos & Technical Files"):
    items = st.session_state.get('attachments_vault', {}).get(record_key, [])
    if not items:
        st.caption("No files, photos, or videos attached to this record yet.")
        return
    st.markdown(f"**{title} ({len(items)})**")
    cols = st.columns(2)
    for idx, item in enumerate(items):
        with cols[idx % 2]:
            st.markdown(f"**{item['name']}** (`{item['size_kb']} KB` • {item['uploaded_at']})")
            mime = item["type"].lower()
            if mime.startswith("image/"):
                st.image(item["bytes"], use_container_width=True)
            elif mime.startswith("video/"):
                st.video(item["bytes"])
            else:
                st.download_button(
                    label=f"⬇️ Download {item['name']}",
                    data=item["bytes"],
                    file_name=item["name"],
                    mime=item["type"],
                    key=f"dl_{record_key}_{idx}_{item['name']}"
                )

def render_legal_literature_box(custom_clauses: list = None):
    with st.expander("⚖️ Official Legal Literature, Warranty Terms & Texas Compliance Disclosures", expanded=True):
        st.markdown(LEGAL_LITERATURE_FULL)
        if custom_clauses:
            st.markdown("**Additional Form-Specific Clauses:**")
            for cl in custom_clauses:
                if cl.strip():
                    st.markdown(f"- {cl.strip()}")

# =====================================================================
# 4. SESSION STATE INITIALIZATION (STRATEGIES, FORMS CONFIG, ASSETS, RECORDS)
# =====================================================================
if 'system_strategy' not in st.session_state:
    st.session_state.system_strategy = (
        "Target Region: San Antonio / Pleasanton / Castroville / San Marcos / South Texas Industrial Corridor. "
        "Focus Verticals: Automotive & Heavy Manufacturing Plants, Gigawatt/Hyperscale Data Centers, HIPAA Medical Facilities, "
        "Commercial Hospitality, Retail Stores & Shopping Centers. "
        "Core Scope: On-site facility support (HVAC, electrical controls, plumbing maintenance, roof leak mitigation, "
        "high-bay LED/ballast lighting, ESD/HEPA cleanroom & industrial 5S sanitation). "
        "Operating Methodology: Automotive Lean Manufacturing (5S, TPM, task-assigned SOP/MOPs, Kaizen 5-Whys). "
        "Labor Rate Schedule: Standard Business Hours (Mon–Fri, 7:00 AM–6:00 PM) at $125/hr Commercial Base or $145/hr Industrial / Mission-Critical; "
        "After-Hours (Mon–Fri, 6:00 PM–7:00 AM) at $165/hr; Weekend & Holiday Emergency Hours (Sat–Sun & Holidays) at $185/hr. "
        "Materials Policy: 35% standard enterprise markup on all wholesale parts and materials."
    )

if 'form_configs' not in st.session_state:
    st.session_state.form_configs = {
        "Quotes": {
            "require_site_walk": True,
            "include_pm_upsell": True,
            "show_tax_exempt_option": True,
            "custom_fields": ["Building Access / Badge Requirement", "Target Start Window"],
            "extra_legal_clauses": ["Quote pricing valid for 15 calendar days from issue date unless material supplier surcharges change."]
        },
        "Work Orders": {
            "require_loto_check": True,
            "require_before_after_media": True,
            "include_5whys_box": True,
            "custom_fields": ["Permit / Master-of-Record Reference", "Client Point-of-Contact On Site"],
            "extra_legal_clauses": ["Technician must verify zero-energy state (LOTO) and sign off on 5S workspace restoration prior to departure."]
        },
        "Job Descriptions": {
            "include_lean_kpis": True,
            "include_ppe_matrix": True,
            "include_licensing_tier": True,
            "custom_fields": ["Shift / On-Call Rotation", "Physical & Clearance Requirements"],
            "extra_legal_clauses": ["All field personnel must complete OSHA 10/30, NFPA 70E awareness, and background screening for HIPAA/Data Center access."]
        },
        "Invoices": {
            "show_itemized_markup": True,
            "auto_72hr_late_fee": True,
            "require_client_signoff": True,
            "custom_fields": ["Customer PO / Cost Center Number", "Approved By (Facility Manager)"],
            "extra_legal_clauses": ["Remit via ACH to avoid 2.9% + $0.30 card processing pass-through. Net 3 days; $50 or 5% penalty applies after 72 hrs."]
        }
    }

def init_data():
    if 'properties' not in st.session_state:
        st.session_state.properties = pd.DataFrame([
            {"Prop_ID": "P001", "Client_Code": "ACCT-MFG-01", "Name": "Southside Automotive Supplier Campus", "Address": "1 Lone Star Pass Corridor, San Antonio, TX", "Vertical": "Automotive & Manufacturing"},
            {"Prop_ID": "P002", "Client_Code": "ACCT-DC-02", "Name": "US-90 West Hyperscale Data Campus", "Address": "Castroville / Medina County Corridor, TX", "Vertical": "Gigawatt Data Center"},
            {"Prop_ID": "P003", "Client_Code": "ACCT-MED-03", "Name": "Alamo Heights Medical Plaza", "Address": "4242 Broadway, San Antonio, TX", "Vertical": "Medical (HIPAA Restricted)"},
            {"Prop_ID": "P004", "Client_Code": "ACCT-RET-04", "Name": "Southside Crossing Shopping Center", "Address": "2810 SE Military Dr, San Antonio, TX", "Vertical": "Retail & Shopping Center"}
        ])

    if 'equipment' not in st.session_state:
        today = date.today()
        st.session_state.equipment = pd.DataFrame([
            {
                "Asset_ID": "A101", "Prop_ID": "P001", "Name": "Main Rooftop Packaged HVAC Unit",
                "Brand": "Carrier", "Model": "48TC", "Serial": "MFG99238",
                "Provider": "CMS Plus LLC (Maintenance Contract)", "Warranty_End": today + timedelta(days=140),
                "Manual_Title": "Carrier 48TC Service & Maintenance Manual (48TC-4-16-01SM)",
                "Manual_URL": "https://www.shareddocs.com/hvac/docs/1009/Public/0F/48TC-4-16-01SM.pdf",
                "Tech_Manual_Notes": "R-410A charging charts, PremierLink/RTU-MP controls, quarterly return filter & outdoor air hood screen wash.",
                "OEM_PM_Schedule": "• **Quarterly:** Replace return filters; wash outdoor air hood inlet screens; inspect belt tension.\n• **Semi-Annual:** Clean coils; verify economizer damper stroke; torque lugs.\n• **Annual:** Heat exchanger, gas pressure & compressor RLA audit."
            },
            {
                "Asset_ID": "A102", "Prop_ID": "P002", "Name": "Data Hall Direct Expansion CRAC Unit",
                "Brand": "Vertiv Liebert", "Model": "DS-200", "Serial": "DC44102",
                "Provider": "CMS Plus LLC (Support Contract)", "Warranty_End": today + timedelta(days=260),
                "Manual_Title": "Vertiv Liebert DS Direct Expansion Guide (SL-18826)",
                "Manual_URL": "https://www.vertiv.com/49a483/globalassets/products/thermal-management/room-cooling/liebert-ds-direct-expansion-cooling-system/liebert-ds-installer-user-manual-sl-18826.pdf",
                "Tech_Manual_Notes": "iCOM controller predictive maintenance intervals, infrared humidifier flush, EC fan diagnostics, ESD protocol.",
                "OEM_PM_Schedule": "• **Monthly:** Check iCOM differential pressure; flush humidifier pan; test condensate float.\n• **Quarterly:** Inspect EC plenum fans; check superheat/subcooling; test floor leak rope.\n• **Semi-Annual:** Clean outdoor condenser coils; torque high-voltage blocks (NFPA 70E)."
            },
            {
                "Asset_ID": "A103", "Prop_ID": "P003", "Name": "Server Room Heat Pump & Condensate System",
                "Brand": "Rheem", "Model": "RAWL / RPWL", "Serial": "RH88123",
                "Provider": "CMS Plus LLC (New Installation)", "Warranty_End": date(2027, 5, 20),
                "Manual_Title": "Rheem Commercial Heat Pump Service Manual (92-103191-01)",
                "Manual_URL": "https://resource.bakerdist.com/is/content/Watscocom/Gemaire/rheem_rpwl-120daz_article_1369225430094_en_ii.pdf",
                "Tech_Manual_Notes": "75 VA transformer breaker, demand defrost board sequence, high/low pressure controls.",
                "OEM_PM_Schedule": "• **Monthly (HIPAA Zone):** MERV-13 differential pressure check; inspect condensate pans & safety float.\n• **Quarterly:** Test defrost board & capacitors.\n• **Annual:** Full refrigerant subcooling & drain flush."
            }
        ])

    if 'quotes_db' not in st.session_state:
        st.session_state.quotes_db = [
            {
                "Quote_ID": "Q-2026-101", "Client_Code": "ACCT-DC-02", "Prop_ID": "P002",
                "Vertical": "Gigawatt Data Center", "Trade": "Building Envelope, Roof Leak & ESD/HEPA Industrial Cleaning",
                "Labor_Tier": "$145/hr — Standard Business Hours (Mon–Fri, 7:00 AM–6:00 PM • Industrial / Data Center)", "Hours": 12,
                "Wholesale_Materials": 480.00, "Payment_Method": "ACH / Check ($0 Fee)", "Tax_Exempt": True,
                "Scope_Summary": "Post-construction ULPA/HEPA particulate sweep & TPO roof flashing inspection for Phase 1 Data Hall.",
                "Status": "Sent to Client", "Created_Date": str(date.today()), "Custom_Values": {}
            }
        ]

    if 'jobs' not in st.session_state:
        today = date.today()
        st.session_state.jobs = pd.DataFrame([
            {
                "Job_ID": "J2001", "Client_Code": "ACCT-MFG-01", "Prop_ID": "P001", "Asset_ID": "A101",
                "Assigned_Tech": "Tech-01 (Field Lead)", "Priority": "High — Scheduled PM",
                "Trade": "HVAC & Mechanical", "Doc_Type": "SOP (Standard Operating Procedure)",
                "Description": "Quarterly Carrier 48TC OEM PM & High-Bay LED Audit",
                "SOP_MOP_Text": (
                    "**SOP-MFG-48TC-01: Quarterly Rooftop HVAC & High-Bay Audit**\n"
                    "1. **LOTO Isolation (OSHA 1910.147 / NFPA 70E):** Lock out rooftop disconnect & verify zero voltage.\n"
                    "2. **OEM Filter & Hood Wash (Carrier 48TC-4-16-01SM):** Replace MERV-13 filters; wash permanent outdoor hood screens.\n"
                    "3. **5S Sign-Off:** Clear roof deck, upload before/after photos & video walkthrough, restore power."
                ),
                "Labor_Hours": 4.0, "Labor_Rate": 145.0, "Wholesale_Materials": 100.0,
                "Revenue": 715.00, "Scheduled_Date": today - timedelta(days=5),
                "Status": "In Progress", "Payment_Status": "Unpaid", "PO_Number": "PO-MFG-8841"
            },
            {
                "Job_ID": "J2002", "Client_Code": "ACCT-DC-02", "Prop_ID": "P002", "Asset_ID": "A102",
                "Assigned_Tech": "Tech-02 (Critical Systems)", "Priority": "Mission-Critical (2N Live)",
                "Trade": "Building Envelope, Roof Leak & ESD/HEPA Industrial Cleaning", "Doc_Type": "MOP (Method of Procedure)",
                "Description": "Data Hall Liebert DS-200 Monthly PM & ESD HEPA Sweep",
                "SOP_MOP_Text": (
                    "**MOP-DC-DS200-02: Live Data Hall CRAC PM & ESD Particulate Control**\n"
                    "1. **NOC Check-In:** Confirm 2N redundant CRAC active; maintain 3-ft clearance from EPO buttons.\n"
                    "2. **ESD & HEPA Sweep:** Wear grounded wrist/heel straps; vacuum cold aisles with ULPA/HEPA unit.\n"
                    "3. **Vertiv DS-200 Check (SL-18826):** Check iCOM differential pressure, flush humidifier pan, test leak rope."
                ),
                "Labor_Hours": 5.0, "Labor_Rate": 145.0, "Wholesale_Materials": 166.67,
                "Revenue": 950.00, "Scheduled_Date": today - timedelta(days=1),
                "Status": "Completed", "Payment_Status": "Paid", "PO_Number": "PO-DC-9920"
            }
        ])

    if 'job_descriptions_db' not in st.session_state:
        st.session_state.job_descriptions_db = [
            {
                "JD_ID": "JD-001",
                "Role_Title": "Lead Multi-Craft Facility & MEP Maintenance Technician",
                "Department": "Field Operations — South Texas Corridor",
                "Trade_Classification": "Multi-Craft (HVAC, Electrical Controls, Plumbing & Envelope)",
                "Clearance_Level": "HIPAA + Data Center Biometric + OSHA 30 / NFPA 70E",
                "Compensation_Band": "$32.00 – $44.00 / hr + On-Call Surge Bonus",
                "Overview": (
                    "**Role Purpose:** Execute proactive preventative maintenance (PM), Lean 5S facility upkeep, and rapid root-cause diagnostics "
                    "across automotive manufacturing plants, gigawatt data centers, medical plazas, hospitality, and retail centers.\n\n"
                    "**Core Responsibilities:**\n"
                    "- Follow task-assigned SOPs and live-environment MOPs with strict OSHA 1910.147 LOTO and NFPA 70E safety compliance.\n"
                    "- Perform OEM-scheduled PMs on rooftop HVAC/CRAC systems, high-bay LED lighting/ballasts, commercial plumbing fixtures/condensate pumps, and TPO/EPDM roof flashing.\n"
                    "- Capture serial plates, before/after photos, and video verification in the CMS Plus App for every completed work order."
                ),
                "Created_Date": str(date.today())
            }
        ]

init_data()

# =====================================================================
# 5. FINANCIAL BILLING ENGINE
# =====================================================================
def calculate_advanced_billing(job_id):
    try:
        job_row = st.session_state.jobs[st.session_state.jobs['Job_ID'] == job_id].iloc[0]
        base_amt = float(job_row['Revenue'])
        payment_status = job_row['Payment_Status']
        sched_date = job_row['Scheduled_Date']
        
        cc_processing_fee = (base_amt * 0.029) + 0.30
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
# 6. USER AUTHENTICATION GATEWAY (ALL TEXT BOXES EMPTY)
# =====================================================================
if 'auth' not in st.session_state:
    st.markdown(OPTION_D_DARK_HEADER_SVG, unsafe_allow_html=True)
    st.markdown("[🌐 Return to Public Website (www.cleaningsolutionsplus.com)](https://www.cleaningsolutionsplus.com)")
    
    t1, t2 = st.tabs(["🔒 Secure Login", "📝 Register New Account"])
    with t1:
        username = st.text_input(
            "Corporate Email Address",
            value="",
            placeholder="Enter your corporate email address",
            autocomplete="off"
        )
        password = st.text_input(
            "Password",
            value="",
            type="password",
            placeholder="Enter your password",
            autocomplete="off"
        )
        if st.button("Authenticate Dashboard"):
            clean_user = username.strip().lower()
            if clean_user.endswith("@cleaningsolutionsplus.com") and not clean_user.startswith("tech"):
                st.session_state.auth = True
                st.session_state.role = "Admin"
                st.session_state.user = "Executive Admin"
                st.rerun()
            elif "tech" in clean_user:
                st.session_state.auth = True
                st.session_state.role = "Tech"
                st.session_state.user = "Field Technician"
                st.rerun()
            elif "@" in clean_user and len(clean_user) > 3:
                st.session_state.auth = True
                st.session_state.role = "Customer"
                st.session_state.user = clean_user
                st.rerun()
            else:
                st.error("Please enter a valid corporate email address.")
    with t2:
        st.info("Registrations submit legally binding agreements to our corporate Workspace database.")
        reg_email = st.text_input("Company Email for Registration", value="", placeholder="Enter company email", autocomplete="off")
        reg_vertical = st.selectbox("Primary Facility Vertical", [
            "Automotive & Manufacturing Plant",
            "Gigawatt / Hyperscale Data Center",
            "Medical / Clinical Plaza (HIPAA)",
            "Commercial Hospitality",
            "Retail Store / Shopping Center"
        ])
        reg_agree = st.checkbox("I agree to the CMS Plus Strategic Service Addendum, Warranty & Texas Trade Compliance Disclosures.")
        if st.button("Submit Registration"):
            if reg_agree and "@" in reg_email.strip():
                st.success(f"Account queued for Admin verification ({reg_vertical}).")
            else:
                st.warning("Enter a valid company email and accept the legal agreement.")
    st.stop()

# =====================================================================
# 7. NAVIGATION & SIDEBAR CONTROLS
# =====================================================================
st.sidebar.markdown(OPTION_D_LOGO_SVG, unsafe_allow_html=True)
st.sidebar.write(f"**Session:** {st.session_state.user}")
st.sidebar.write(f"**Role:** {st.session_state.role}")

active_ai = st.session_state.get("last_active_model", REASONING_MODEL)
if client:
    st.sidebar.success(f"🟢 AI Online: `{active_ai}` + `{FAST_MODEL}`")
else:
    st.sidebar.error("🔴 AI Offline: Add API Key in Secrets")

if st.session_state.role == "Admin":
    with st.sidebar.expander("🛠️ AI Dynamic Strategy Engine", expanded=False):
        instruction = st.text_area(
            "Direct AI to update app logic:",
            value="",
            placeholder="Enter policy or pricing update instruction..."
        )
        if st.button("Update Strategy Rules"):
            if not instruction.strip():
                st.warning("Enter an instruction before updating.")
            else:
                with st.spinner("Updating logic..."):
                    prompt = (
                        f"Current Strategy: {st.session_state.system_strategy}\n"
                        f"Update it based on this instruction: {instruction}.\n"
                        "Return ONLY the updated strategy string."
                    )
                    updated_text = run_gemini(prompt, task_type="fast")
                    if updated_text:
                        st.session_state.system_strategy = updated_text
                        st.success("System strategy updated.")

if st.sidebar.button("Log Out"):
    del st.session_state.auth
    st.rerun()

# =====================================================================
# 8. ADMIN COMMAND MODULES (FULL FORMS, MEDIA ATTACHMENTS & FORM BUILDER)
# =====================================================================
if st.session_state.role == "Admin":
    menu = st.sidebar.radio("Navigation", [
        "📈 Admin Command Center",
        "💰 Quotes & Proposals (Branded + Media)",
        "📋 Work Orders & SOP/MOPs (Branded + Media)",
        "👔 Job Descriptions & Role Specs",
        "🧾 Branded Invoices & Billing",
        "📚 Asset Vault, OEM Manuals & PMs",
        "⚙️ Form Improvement & Field Customizer",
        "🔄 Cloud Workspace Sync"
    ])

    if menu == "📈 Admin Command Center":
        render_branded_form_header("Executive Operations Command Center", "CMD-2026-LIVE", "OPERATIONAL")
        st.info(f"💡 **Active Lean Operating Strategy:** {st.session_state.system_strategy}")
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Active Quotes", len(st.session_state.quotes_db))
        c2.metric("Dispatched Work Orders", len(st.session_state.jobs))
        c3.metric("Tracked Site Assets", len(st.session_state.equipment), delta="100% OEM Manuals")
        c4.metric("Role Descriptions", len(st.session_state.job_descriptions_db))

        st.subheader("⏱️ Active Service Window & Labor Rate Schedule")
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Standard Business (Commercial)", "$125.00 / hr", "Mon–Fri • 7:00 AM–6:00 PM")
        r2.metric("Standard Business (Industrial/DC)", "$145.00 / hr", "Mon–Fri • 7:00 AM–6:00 PM")
        r3.metric("After-Hours Service", "$165.00 / hr", "Mon–Fri • 6:00 PM–7:00 AM")
        r4.metric("Weekend & Holiday Emergency", "$185.00 / hr", "Sat–Sun & Holidays • 24/7")

        st.subheader("⚠️ Overdue Invoices & Auto Penalties")
        unpaid_jobs = st.session_state.jobs[st.session_state.jobs['Payment_Status'] == "Unpaid"]
        if unpaid_jobs.empty:
            st.success("No overdue accounts receivable.")
        else:
            for _, row in unpaid_jobs.iterrows():
                finances = calculate_advanced_billing(row['Job_ID'])
                st.error(f"Work Order: {row['Job_ID']} | Account: {row['Client_Code']} | Scheduled: {row['Scheduled_Date']}")
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Base Invoice", f"${finances['Base']:.2f}")
                m2.metric("CC Fee (2.9%+$0.30)", f"${finances['CC_Fee']:.2f}")
                m3.metric("Late Fee (Auto)", f"${finances['Late_Fee']:.2f}", delta=f"{finances['Days_Overdue']} Days Overdue")
                m4.metric("Total Due", f"${finances['Total']:.2f}")

    elif menu == "💰 Quotes & Proposals (Branded + Media)":
        new_q_id = f"Q-2026-{101 + len(st.session_state.quotes_db)}"
        render_branded_form_header("Commercial & Industrial Quote / Proposal Form", new_q_id, "DRAFTING")
        q_cfg = st.session_state.form_configs["Quotes"]

        col1, col2 = st.columns(2)
        with col1:
            q_client = st.selectbox("Customer Account", st.session_state.properties['Client_Code'].unique().tolist())
            q_props = st.session_state.properties[st.session_state.properties['Client_Code'] == q_client]
            q_prop = st.selectbox("Facility Location", q_props['Prop_ID'].tolist())
            q_vertical = st.selectbox("Industry Vertical", [
                "Automotive & Manufacturing Plant",
                "Gigawatt / Hyperscale Data Center",
                "Medical / Clinical Plaza (HIPAA)",
                "Commercial Hospitality",
                "Retail Store / Shopping Center"
            ])
            q_trade = st.selectbox("Primary Service / Trade System", [
                "Full-Spectrum Integrated Facility Maintenance (MEP + Envelope)",
                "HVAC & Mechanical Systems",
                "Electrical Controls & High-Bay Lighting (NEC / NFPA 70E)",
                "Plumbing & Condensate / Cooling Loops (IPC)",
                "Roof Leak Mitigation & Building Envelope",
                "ESD / HEPA Cleanroom & Industrial 5S Sanitation"
            ])
        with col2:
            q_tier = st.selectbox("Service Window / Labor Rate Tier", [
                "$125/hr — Standard Business Hours (Mon–Fri, 7:00 AM–6:00 PM • Commercial)",
                "$145/hr — Standard Business Hours (Mon–Fri, 7:00 AM–6:00 PM • Industrial / Data Center)",
                "$165/hr — After-Hours Service (Mon–Fri, 6:00 PM–7:00 AM)",
                "$185/hr — Weekend & Holiday Emergency Hours (Sat–Sun & Holidays)"
            ])
            q_hours = st.number_input("Estimated Technician Hours", min_value=1.0, step=0.5, value=6.0)
            q_raw_mat = st.number_input("Wholesale Materials / Parts Cost ($)", min_value=0.0, step=25.0, value=250.0)
            q_pay = st.selectbox("Settlement Method", ["ACH / Check ($0 Fee)", "Credit Card (2.9% + $0.30)"])
            q_tax_exempt = st.selectbox("Tax Status", ["Tax-Exempt Capital / Resale Certificate on File", "Standard Texas Commercial Sales Tax Applies"]) if q_cfg["show_tax_exempt_option"] else "Standard"

        custom_q_vals = {}
        if q_cfg["custom_fields"]:
            st.markdown("**Additional Quote Fields (Configurable):**")
            c_cols = st.columns(len(q_cfg["custom_fields"]))
            for idx, fname in enumerate(q_cfg["custom_fields"]):
                with c_cols[idx]:
                    custom_q_vals[fname] = st.text_input(fname, value="", placeholder=f"Enter {fname.lower()}...", key=f"q_cf_{idx}")

        q_scope = st.text_area(
            "Detailed Scope of Work & Site Walk Notes:",
            value="",
            placeholder="Describe site conditions, equipment models, Lean 5S/PM scope, and deliverables..."
        )

        q_uploads = st.file_uploader(
            "📎 Attach Site Walkthrough Photos, Videos, Blueprints, or PDF Specs to Quote:",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "webp", "mp4", "mov", "avi", "pdf", "docx", "xlsx", "csv"],
            key="quote_uploader"
        )
        if q_uploads:
            store_uploaded_attachments(q_uploads, new_q_id)
            render_attachments_gallery(new_q_id, "Preview of Attached Quote Media & Documents")

        if 'draft_quote_ai' not in st.session_state:
            st.session_state.draft_quote_ai = ""

        if st.button("🤖 Generate AI Lean Commercial Proposal"):
            if not q_scope.strip():
                st.warning("Enter the Detailed Scope of Work first.")
            else:
                with st.spinner("Generating branded commercial/industrial proposal..."):
                    prompt = (
                        f"Operating Strategy: {st.session_state.system_strategy}\n"
                        f"Create a formal commercial/industrial proposal for {q_client} ({q_vertical} — {q_trade}).\n"
                        f"Scope: {q_scope}\n"
                        f"Service Window & Rate Tier: {q_tier}, Hours: {q_hours}, Wholesale Materials: ${q_raw_mat:.2f} (apply 35% markup).\n"
                        f"Include PM upsell recommendation: {q_cfg['include_pm_upsell']}. "
                        "Structure with Executive Summary, Lean 5S/Kaizen Execution Plan, Itemized Investment, and Next Steps."
                    )
                    res = run_gemini(prompt, task_type="reasoning")
                    if res:
                        st.session_state.draft_quote_ai = res

        if st.session_state.draft_quote_ai:
            st.markdown(st.session_state.draft_quote_ai)

        if st.button("💾 Save Branded Quote & Attachments"):
            if not q_scope.strip():
                st.warning("Please enter a Scope of Work before saving.")
            else:
                st.session_state.quotes_db.append({
                    "Quote_ID": new_q_id, "Client_Code": q_client, "Prop_ID": q_prop,
                    "Vertical": q_vertical, "Trade": q_trade, "Labor_Tier": q_tier,
                    "Hours": q_hours, "Wholesale_Materials": q_raw_mat,
                    "Payment_Method": q_pay, "Tax_Exempt": (q_tax_exempt.startswith("Tax-Exempt")),
                    "Scope_Summary": q_scope.strip(), "Status": "Saved & Ready",
                    "Created_Date": str(date.today()), "Custom_Values": custom_q_vals
                })
                st.session_state.draft_quote_ai = ""
                st.success(f"Quote {new_q_id} saved with Option D branding, legal disclosures, and attached media!")

        render_legal_literature_box(q_cfg["extra_legal_clauses"])

        st.subheader("📂 Saved Branded Quotes & Attached Media")
        for q_item in reversed(st.session_state.quotes_db):
            rate_num = (
                185.0 if "185" in q_item["Labor_Tier"] else
                165.0 if "165" in q_item["Labor_Tier"] else
                145.0 if "145" in q_item["Labor_Tier"] else 125.0
            )
            est_tot = (rate_num * q_item["Hours"]) + (q_item["Wholesale_Materials"] * 1.35)
            with st.expander(f"{q_item['Quote_ID']} | {q_item['Client_Code']} — {q_item['Vertical']} | Est. Total: ${est_tot:,.2f}"):
                st.write(f"**Trade System:** {q_item['Trade']} | **Labor Tier:** {q_item['Labor_Tier']} ({q_item['Hours']} hrs)")
                st.write(f"**Scope:** {q_item['Scope_Summary']}")
                render_attachments_gallery(q_item['Quote_ID'])

    elif menu == "📋 Work Orders & SOP/MOPs (Branded + Media)":
        new_wo_id = f"J{2001 + len(st.session_state.jobs)}"
        render_branded_form_header("Field Work Order & SOP / MOP Dispatch Form", new_wo_id, "DISPATCH READY")
        wo_cfg = st.session_state.form_configs["Work Orders"]

        col1, col2 = st.columns(2)
        with col1:
            wo_client = st.selectbox("Customer Account", st.session_state.properties['Client_Code'].unique().tolist())
            matching_props = st.session_state.properties[st.session_state.properties['Client_Code'] == wo_client]
            wo_prop = st.selectbox("Facility Location", matching_props['Prop_ID'].tolist())
            matching_assets = st.session_state.equipment[st.session_state.equipment['Prop_ID'] == wo_prop]
            asset_options = matching_assets['Asset_ID'].tolist() if not matching_assets.empty else st.session_state.equipment['Asset_ID'].tolist()
            wo_asset = st.selectbox("Target Equipment / System", asset_options)
            wo_trade = st.selectbox("Primary Trade System", [
                "HVAC & Mechanical",
                "Electrical Controls & High-Bay Lighting (NEC / NFPA 70E)",
                "Plumbing & Condensate / Cooling Loops (IPC)",
                "Building Envelope, Roof Leak & ESD/HEPA Industrial Cleaning"
            ])
        with col2:
            wo_tech = st.selectbox("Assign to Technician", [
                "Tech-01 (Field Lead)",
                "Tech-02 (Critical Systems & Data Centers)",
                "Tech-03 (MEP Controls & Lighting)"
            ])
            wo_priority = st.selectbox("Dispatch Priority Level", [
                "Standard Preventative Maintenance (Scheduled)",
                "High — Operational Impact",
                "Mission-Critical (2N Live Data Center / Plant Line)",
                "After-Hours / Weekend Emergency Response (24/7)"
            ])
            wo_doc_type = st.selectbox("Required Procedure Standard", [
                "SOP (Standard Operating Procedure)",
                "MOP (Method of Procedure — Live / Critical Environment)"
            ])
            wo_po = st.text_input("Client PO / Work Permit Number", value="", placeholder="Enter client PO or permit #")

        c_fin1, c_fin2, c_fin3 = st.columns(3)
        with c_fin1:
            wo_rate_label = st.selectbox("Service Window & Billing Rate", [
                "$125.00/hr — Standard Business Hours (Mon–Fri 7am–6pm • Commercial)",
                "$145.00/hr — Standard Business Hours (Mon–Fri 7am–6pm • Industrial / Data Center)",
                "$165.00/hr — After-Hours Service (Mon–Fri 6pm–7am)",
                "$185.00/hr — Weekend & Holiday Emergency (Sat–Sun & Holidays)"
            ])
            wo_rate = (
                185.0 if "185" in wo_rate_label else
                165.0 if "165" in wo_rate_label else
                145.0 if "145" in wo_rate_label else 125.0
            )
        with c_fin2:
            wo_hours = st.number_input("Scheduled Labor Hours", min_value=1.0, step=0.5, value=4.0)
        with c_fin3:
            wo_mat = st.number_input("Wholesale Materials ($)", min_value=0.0, step=25.0, value=150.0)

        custom_wo_vals = {}
        if wo_cfg["custom_fields"]:
            c_cols = st.columns(len(wo_cfg["custom_fields"]))
            for idx, fname in enumerate(wo_cfg["custom_fields"]):
                with c_cols[idx]:
                    custom_wo_vals[fname] = st.text_input(fname, value="", placeholder=f"Enter {fname.lower()}...", key=f"wo_cf_{idx}")

        wo_desc = st.text_input("Work Order Title & Task Summary:", value="", placeholder="Enter clear work order title & task scope...")

        wo_uploads = st.file_uploader(
            "📎 Attach Field Photos, Fault Videos, Wiring Diagrams, or OEM PDFs to Work Order:",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "webp", "mp4", "mov", "avi", "pdf", "docx", "xlsx", "csv"],
            key="wo_uploader"
        )
        if wo_uploads:
            store_uploaded_attachments(wo_uploads, new_wo_id)
            render_attachments_gallery(new_wo_id, "Attached Work Order Media & Files")

        if 'draft_sop_mop' not in st.session_state:
            st.session_state.draft_sop_mop = ""

        if st.button("🤖 Generate AI SOP / MOP for Work Order"):
            if not wo_desc.strip():
                st.warning("Enter the Work Order Title & Task Summary first.")
            else:
                asset_row = st.session_state.equipment[st.session_state.equipment['Asset_ID'] == wo_asset].iloc[0]
                with st.spinner("Generating OEM-aligned SOP/MOP..."):
                    sop_prompt = (
                        f"Create a formal {wo_doc_type} for Cleaning & Maintenance Solutions Plus LLC.\n"
                        f"Work Order: {wo_desc} | Trade: {wo_trade} | Priority: {wo_priority}\n"
                        f"Equipment: {asset_row['Brand']} {asset_row['Model']} ({asset_row['Name']})\n"
                        f"OEM Manual Reference: {asset_row['Manual_Title']} — {asset_row['Tech_Manual_Notes']}\n"
                        "Include: (1) PPE & OSHA 1910.147 LOTO / NFPA 70E safety isolation, "
                        "(2) Numbered step-by-step checklist, (3) Kaizen 5-Whys root-cause check & backout steps, "
                        "and (4) 5S verification & photo/video closeout."
                    )
                    generated_doc = run_gemini(sop_prompt, task_type="reasoning")
                    if generated_doc:
                        st.session_state.draft_sop_mop = generated_doc

        sop_editor = st.text_area(
            "Assigned SOP / MOP Execution Checklist:",
            value=st.session_state.draft_sop_mop,
            height=200,
            placeholder="Generate AI SOP/MOP above or type custom technician instructions..."
        )

        if st.button("✅ Dispatch Work Order & SOP/MOP to Technician"):
            if not wo_desc.strip() or not sop_editor.strip():
                st.warning("Please provide both a Work Order Title and SOP/MOP instructions.")
            else:
                calc_rev = (wo_rate * wo_hours) + (wo_mat * 1.35)
                new_wo = {
                    "Job_ID": new_wo_id, "Client_Code": wo_client, "Prop_ID": wo_prop, "Asset_ID": wo_asset,
                    "Assigned_Tech": wo_tech, "Priority": wo_priority, "Trade": wo_trade,
                    "Doc_Type": wo_doc_type, "Description": wo_desc.strip(), "SOP_MOP_Text": sop_editor.strip(),
                    "Labor_Hours": wo_hours, "Labor_Rate": wo_rate, "Wholesale_Materials": wo_mat,
                    "Revenue": round(calc_rev, 2), "Scheduled_Date": date.today(),
                    "Status": "Assigned", "Payment_Status": "Unpaid", "PO_Number": wo_po.strip() or "N/A"
                }
                st.session_state.jobs = pd.concat([st.session_state.jobs, pd.DataFrame([new_wo])], ignore_index=True)
                st.session_state.draft_sop_mop = ""
                st.success(f"Work Order {new_wo_id} dispatched to {wo_tech} (${calc_rev:,.2f} @ ${wo_rate:.2f}/hr)!")

        render_legal_literature_box(wo_cfg["extra_legal_clauses"])

        st.subheader("📂 Dispatched Work Orders & Attached Field Media")
        for _, jrow in st.session_state.jobs.iterrows():
            with st.expander(f"{jrow['Job_ID']} | {jrow['Description']} → {jrow['Assigned_Tech']} [{jrow['Status']}]"):
                st.markdown(f"**Priority:** {jrow.get('Priority', 'Standard')} | **Trade:** {jrow.get('Trade', 'MEP')} | **Rate:** `${float(jrow.get('Labor_Rate', 125.0)):.2f}/hr` | **PO #:** `{jrow.get('PO_Number', 'N/A')}`")
                st.markdown(jrow['SOP_MOP_Text'])
                render_attachments_gallery(jrow['Job_ID'])

    elif menu == "👔 Job Descriptions & Role Specs":
        new_jd_id = f"JD-{1 + len(st.session_state.job_descriptions_db):03d}"
        render_branded_form_header("Position & Role Description Form", new_jd_id, "HR & OPERATIONS STANDARD")
        jd_cfg = st.session_state.form_configs["Job Descriptions"]

        c1, c2 = st.columns(2)
        with c1:
            jd_title = st.text_input("Position / Role Title:", value="", placeholder="e.g., Commercial HVAC & Controls Field Technician")
            jd_dept = st.selectbox("Department / Division", [
                "Field Operations — South Texas Industrial Corridor",
                "Mission-Critical Data Center Support Team",
                "Commercial Hospitality & Retail Maintenance",
                "HIPAA Medical Facility Compliance Team"
            ])
            jd_trade = st.selectbox("Primary Trade Classification", [
                "Multi-Craft (HVAC, Electrical Controls, Plumbing & Envelope)",
                "HVAC / Refrigeration Specialist (EPA 608 Universal)",
                "Electrical Controls & High-Bay Lighting (NEC / NFPA 70E)",
                "Plumbing & Mechanical Piping Maintenance (IPC)",
                "ESD / HEPA Cleanroom & Lean 5S Specialist"
            ])
        with c2:
            jd_clearance = st.selectbox("Required Safety & Site Clearance", [
                "OSHA 10 + Background Check (Commercial Standard)",
                "OSHA 30 + NFPA 70E Arc-Flash + Data Center Biometric",
                "HIPAA Clinical Restricted + Bloodborne Pathogens",
                "Automotive Plant LOTO + Fall Protection Certified"
            ])
            jd_comp = st.selectbox("Compensation & Rate Band", [
                "$24.00 – $30.00 / hr (Facility Support Tech I)",
                "$30.00 – $38.00 / hr (Multi-Craft Field Tech II)",
                "$38.00 – $48.00 / hr (Lead Critical Systems Specialist)",
                "Salaried Operations Supervisor + Performance Bonus"
            ])
            jd_schedule = st.selectbox("Shift & Dispatch Schedule", [
                "Standard Business Hours (Mon–Fri) + Rotating After-Hours/Weekend On-Call",
                "2nd / 3rd Shift Plant & Retail Support",
                "24/7 Mission-Critical Data Center Shift Rotation"
            ])

        custom_jd_vals = {}
        if jd_cfg["custom_fields"]:
            c_cols = st.columns(len(jd_cfg["custom_fields"]))
            for idx, fname in enumerate(jd_cfg["custom_fields"]):
                with c_cols[idx]:
                    custom_jd_vals[fname] = st.text_input(fname, value="", placeholder=f"Enter {fname.lower()}...", key=f"jd_cf_{idx}")

        jd_notes = st.text_input("Specific Role Focus / Equipment Notes:", value="", placeholder="Enter specific equipment, territory, or Lean KPI focus...")

        jd_uploads = st.file_uploader(
            "📎 Attach Training Videos, PPE Guides, Org Charts, or Certification Forms:",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "mp4", "mov", "pdf", "docx"],
            key="jd_uploader"
        )
        if jd_uploads:
            store_uploaded_attachments(jd_uploads, new_jd_id)
            render_attachments_gallery(new_jd_id, "Attached Role Training Media & Forms")

        if 'draft_jd_text' not in st.session_state:
            st.session_state.draft_jd_text = ""

        if st.button("🤖 Generate AI Lean Job Description"):
            if not jd_title.strip():
                st.warning("Enter a Position / Role Title first.")
            else:
                with st.spinner("Drafting branded job description..."):
                    jd_prompt = (
                        f"Draft a comprehensive, professional Job Description for Cleaning & Maintenance Solutions Plus LLC (CMS Plus).\n"
                        f"Role Title: {jd_title} | Department: {jd_dept} | Trade: {jd_trade}\n"
                        f"Clearance/Safety: {jd_clearance} | Schedule: {jd_schedule} | Focus: {jd_notes}\n"
                        "Include: Role Purpose, Automotive Lean 5S & Kaizen Daily Expectations, Technical & Safety Duties, "
                        "and Required Certifications/Physical Standards."
                    )
                    res = run_gemini(jd_prompt, task_type="reasoning")
                    if res:
                        st.session_state.draft_jd_text = res

        jd_editor = st.text_area(
            "Job Description Content:",
            value=st.session_state.draft_jd_text,
            height=220,
            placeholder="Generate with AI above or enter full job description details..."
        )

        if st.button("💾 Save Branded Job Description"):
            if not jd_title.strip() or not jd_editor.strip():
                st.warning("Please enter both a Role Title and Job Description content.")
            else:
                st.session_state.job_descriptions_db.append({
                    "JD_ID": new_jd_id, "Role_Title": jd_title.strip(), "Department": jd_dept,
                    "Trade_Classification": jd_trade, "Clearance_Level": jd_clearance,
                    "Compensation_Band": jd_comp, "Overview": jd_editor.strip(),
                    "Created_Date": str(date.today())
                })
                st.session_state.draft_jd_text = ""
                st.success(f"Job Description {new_jd_id} ({jd_title}) saved with Option D branding!")

        render_legal_literature_box(jd_cfg["extra_legal_clauses"])

        st.subheader("📂 Active CMS Plus Job Descriptions")
        for jd in reversed(st.session_state.job_descriptions_db):
            with st.expander(f"{jd['JD_ID']} — {jd['Role_Title']} ({jd['Compensation_Band']})"):
                st.markdown(f"**Department:** {jd['Department']} | **Clearance:** {jd['Clearance_Level']}")
                st.markdown(jd['Overview'])
                render_attachments_gallery(jd['JD_ID'])

    elif menu == "🧾 Branded Invoices & Billing":
        inv_cfg = st.session_state.form_configs["Invoices"]
        sel_job = st.selectbox("Select Work Order to Generate Branded Invoice:", st.session_state.jobs['Job_ID'].tolist())
        j_row = st.session_state.jobs[st.session_state.jobs['Job_ID'] == sel_job].iloc[0]
        inv_id = f"INV-{sel_job}"

        render_branded_form_header("Official Commercial Tax & Service Invoice", inv_id, j_row['Payment_Status'].upper())

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**Bill To Account:** `{j_row['Client_Code']}`")
            st.markdown(f"**Facility ID:** `{j_row['Prop_ID']}` | **Asset ID:** `{j_row['Asset_ID']}`")
            st.markdown(f"**Work Order Ref:** `{j_row['Job_ID']}` | **Client PO #:** `{j_row.get('PO_Number', 'N/A')}`")
        with c2:
            inv_terms = st.selectbox("Payment Terms", [
                "Net 3 Days (72-Hr Late Penalty Applies)",
                "Due Upon Receipt (ACH / Wire)",
                "Net 15 Days (Approved Enterprise Account)",
                "Net 30 Days (Master Service Agreement)"
            ])
            inv_pay_method = st.selectbox("Settlement Method", [
                "ACH / Corporate Check ($0 Processing Fee)",
                "Credit Card (2.9% + $0.30 Pass-Through Applies)"
            ])

        custom_inv_vals = {}
        if inv_cfg["custom_fields"]:
            c_cols = st.columns(len(inv_cfg["custom_fields"]))
            for idx, fname in enumerate(inv_cfg["custom_fields"]):
                with c_cols[idx]:
                    custom_inv_vals[fname] = st.text_input(fname, value="", placeholder=f"Enter {fname.lower()}...", key=f"inv_cf_{idx}")

        fin = calculate_advanced_billing(sel_job)
        l_hrs = float(j_row.get('Labor_Hours', 4.0))
        default_rate = float(j_row.get('Labor_Rate', 125.0))
        rate_options = [
            "$125.00/hr — Standard Business Hours (Mon–Fri 7am–6pm • Commercial)",
            "$145.00/hr — Standard Business Hours (Mon–Fri 7am–6pm • Industrial / Data Center)",
            "$165.00/hr — After-Hours Service (Mon–Fri 6pm–7am)",
            "$185.00/hr — Weekend & Holiday Emergency (Sat–Sun & Holidays)"
        ]
        default_idx = 3 if default_rate >= 185 else (2 if default_rate >= 165 else (1 if default_rate >= 145 else 0))
        inv_rate_sel = st.selectbox("Billed Service Window Rate Tier", rate_options, index=default_idx)
        l_rate = (
            185.0 if "185" in inv_rate_sel else
            165.0 if "165" in inv_rate_sel else
            145.0 if "145" in inv_rate_sel else 125.0
        )

        w_mat = float(j_row.get('Wholesale_Materials', 0.0))
        mat_billed = w_mat * 1.35
        labor_billed = l_hrs * l_rate
        recalc_base = labor_billed + mat_billed
        cc_fee = ((recalc_base * 0.029) + 0.30) if inv_pay_method.startswith("Credit Card") else 0.0
        late_fee = (max(50.00, recalc_base * 0.05) if (fin['Days_Overdue'] > 3 and j_row['Payment_Status'] == 'Unpaid' and inv_cfg["auto_72hr_late_fee"]) else 0.0)
        grand_total = recalc_base + cc_fee + late_fee

        st.markdown("### 📊 Itemized Service & Materials Breakdown")
        line_items = pd.DataFrame([
            {"Line": "01", "Description": f"Technical Field Labor ({inv_rate_sel.split('—')[1].strip()}) — {j_row['Description']}", "Qty / Hrs": f"{l_hrs:.1f} hrs", "Unit Rate": f"${l_rate:,.2f}", "Amount": f"${labor_billed:,.2f}"},
            {"Line": "02", "Description": "Commercial Parts & Materials (Includes 35% Enterprise Markup)", "Qty / Hrs": "1 Lot", "Unit Rate": f"${mat_billed:,.2f}", "Amount": f"${mat_billed:,.2f}"},
            {"Line": "03", "Description": "Payment Processing Pass-Through (2.9% + $0.30 if Card)", "Qty / Hrs": "1", "Unit Rate": f"${cc_fee:,.2f}", "Amount": f"${cc_fee:,.2f}"},
            {"Line": "04", "Description": f"72-Hour Overdue Late Fee ({fin['Days_Overdue']} days past due)", "Qty / Hrs": "1", "Unit Rate": f"${late_fee:,.2f}", "Amount": f"${late_fee:,.2f}"}
        ])
        st.table(line_items)

        m1, m2, m3 = st.columns(3)
        m1.metric("Labor & Marked-Up Materials", f"${recalc_base:,.2f}")
        m2.metric("Fees & Late Penalties", f"${cc_fee + late_fee:,.2f}")
        m3.metric("TOTAL BALANCE DUE", f"${grand_total:,.2f}")

        inv_uploads = st.file_uploader(
            "📎 Attach Proof-of-Service Photos, Walkthrough Videos, or Signed Delivery Receipts to Invoice:",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "webp", "mp4", "mov", "pdf"],
            key=f"inv_uploader_{sel_job}"
        )
        if inv_uploads:
            store_uploaded_attachments(inv_uploads, inv_id)

        render_attachments_gallery(inv_id, "Invoice Proof-of-Completion Media & Receipts")
        render_attachments_gallery(sel_job, "Linked Work Order Field Photos & Videos")

        if st.button("✅ Mark Invoice as PAID"):
            st.session_state.jobs.loc[st.session_state.jobs['Job_ID'] == sel_job, 'Payment_Status'] = "Paid"
            st.success(f"Invoice {inv_id} marked as PAID!")
            st.rerun()

        render_legal_literature_box(inv_cfg["extra_legal_clauses"])

    elif menu == "📚 Asset Vault, OEM Manuals & PMs":
        render_branded_form_header("Customer Asset Vault, OEM Manuals & PM Programs", "VAULT-2026", "PREVENTATIVE")

        with st.form("add_asset_pm_form", clear_on_submit=True):
            st.write("**Register Customer Asset & Auto-Generate OEM Manual + PM Program**")
            c1, c2 = st.columns(2)
            with c1:
                p_id = st.selectbox("Property Location", st.session_state.properties['Prop_ID'].tolist())
                a_name = st.text_input("Asset / System Name", value="", placeholder="Enter equipment or system name...")
                a_brand = st.selectbox("Manufacturer / Brand", [
                    "Carrier", "Trane", "Vertiv Liebert", "Rheem", "York", "Lennox", "Daikin", "Lithonia Lighting", "Other / Custom"
                ])
            with c2:
                a_model = st.text_input("Model Number", value="", placeholder="Enter exact model number...")
                a_serial = st.text_input("Serial Number", value="", placeholder="Enter serial number...")
                a_provider = st.selectbox("Service Coverage Tier", [
                    "CMS Plus LLC (Preventative Maintenance Contract)",
                    "CMS Plus LLC (New Turnkey Installation)",
                    "Pre-existing / Third Party Equipment"
                ])
            a_warranty = st.date_input("Warranty Expiration Date")
            
            if st.form_submit_button("🤖 Register Asset, Attach OEM Manuals & Build PM Schedule"):
                if not a_name.strip():
                    st.warning("Please enter the Asset / System Name.")
                else:
                    with st.spinner(f"Retrieving {a_brand} {a_model} OEM manual specs & PM schedule..."):
                        pm_prompt = (
                            f"For a commercial/industrial {a_brand} {a_model} ({a_name}):\n"
                            "Provide two clearly separated sections:\n"
                            "SECTION 1 - TECH_MANUAL_NOTES: Key technical service specs, refrigerant/electrical notes, critical pressure/torque limits, and troubleshooting checkpoints.\n"
                            "SECTION 2 - OEM_PM_SCHEDULE: Complete customer-ready Preventative Maintenance (PM) schedule broken down by Monthly, Quarterly, Semi-Annual, and Annual intervals."
                        )
                        ai_asset_data = run_gemini(pm_prompt, task_type="reasoning")
                        tech_notes = "Standard OEM diagnostic & LOTO service procedures on file."
                        pm_sched = "• **Quarterly:** Filter & belt inspection.\n• **Semi-Annual:** Coil cleaning & torque check.\n• **Annual:** Full OEM audit."
                        if ai_asset_data and "SECTION 2" in ai_asset_data:
                            parts = ai_asset_data.split("SECTION 2")
                            tech_notes = parts[0].replace("SECTION 1 - TECH_MANUAL_NOTES:", "").strip()
                            pm_sched = parts[1].replace("- OEM_PM_SCHEDULE:", "").strip()
                        elif ai_asset_data:
                            pm_sched = ai_asset_data

                        new_row = {
                            "Asset_ID": f"A{len(st.session_state.equipment)+101}",
                            "Prop_ID": p_id, "Name": a_name.strip(), "Brand": a_brand,
                            "Model": a_model.strip(), "Serial": a_serial.strip(), "Provider": a_provider,
                            "Warranty_End": a_warranty,
                            "Manual_Title": f"{a_brand} {a_model.strip()} Official Service & Technical Manual (Indexed)",
                            "Manual_URL": "",
                            "Tech_Manual_Notes": tech_notes,
                            "OEM_PM_Schedule": pm_sched
                        }
                        st.session_state.equipment = pd.concat([st.session_state.equipment, pd.DataFrame([new_row])], ignore_index=True)
                        st.success(f"Asset {new_row['Asset_ID']} registered with OEM Manual & PM Program!")

        st.subheader("📂 On-File Customer Asset Manuals, Media & PM Schedules")
        for _, asset in st.session_state.equipment.iterrows():
            aid = asset['Asset_ID']
            with st.expander(f"{aid} — {asset['Brand']} {asset['Model']} ({asset['Name']}) | Site: {asset['Prop_ID']}", expanded=True):
                st.markdown(f"**📘 Attached Manual on File:** `{asset['Manual_Title']}`")
                if asset.get('Manual_URL'):
                    st.markdown(f"[🔗 Open / Download OEM Service Manual PDF]({asset['Manual_URL']})")
                st.info(f"**🔧 Technician Manual Notes:** {asset['Tech_Manual_Notes']}")
                st.markdown("**📅 Manufacturer-Recommended PM Schedule:**")
                st.markdown(asset['OEM_PM_Schedule'])
                asset_files = st.file_uploader(
                    f"📎 Upload OEM Manual PDF, Nameplate Photo, or Inspection Video for {aid}:",
                    accept_multiple_files=True,
                    type=["pdf", "png", "jpg", "jpeg", "mp4", "mov"],
                    key=f"asset_up_{aid}"
                )
                if asset_files:
                    store_uploaded_attachments(asset_files, aid)
                render_attachments_gallery(aid, f"On-File Manuals & Media for {aid}")

    elif menu == "⚙️ Form Improvement & Field Customizer":
        render_branded_form_header("Continuous Improvement (Kaizen) Form Customizer", "KAIZEN-FORMS", "ADMIN STUDIO")
        st.write("Customize fields, toggles, and legal clauses across **Quotes**, **Work Orders**, **Job Descriptions**, and **Invoices**, or ask AI to recommend Lean improvements.")

        target_form = st.selectbox("Select Form to Customize & Improve:", [
            "Quotes", "Work Orders", "Job Descriptions", "Invoices"
        ])
        cfg = st.session_state.form_configs[target_form]

        st.markdown(f"### 🛠️ Customize `{target_form}` Form Structure")
        c1, c2 = st.columns(2)
        with c1:
            new_field_name = st.text_input("Add New Custom Input Field to Form:", value="", placeholder="e.g., Crane / Lift Access Clearance")
            if st.button("➕ Add Custom Field"):
                if new_field_name.strip() and new_field_name.strip() not in cfg["custom_fields"]:
                    cfg["custom_fields"].append(new_field_name.strip())
                    st.success(f"Added '{new_field_name.strip()}' to {target_form} form!")
                    st.rerun()
        with c2:
            new_clause = st.text_input("Add Custom Legal / Compliance Clause to Form:", value="", placeholder="e.g., After-hours badge escort required...")
            if st.button("⚖️ Add Legal Clause"):
                if new_clause.strip():
                    cfg["extra_legal_clauses"].append(new_clause.strip())
                    st.success(f"Added legal clause to {target_form} form!")
                    st.rerun()

        st.markdown("**Active Custom Fields on This Form:**")
        if cfg["custom_fields"]:
            rem_field = st.selectbox("Select Field to Remove (Optional):", ["(Keep All)"] + cfg["custom_fields"])
            if rem_field != "(Keep All)" and st.button("🗑️ Remove Selected Field"):
                cfg["custom_fields"].remove(rem_field)
                st.success(f"Removed '{rem_field}'.")
                st.rerun()
        else:
            st.caption("No custom fields added yet.")

        st.markdown("---")
        st.subheader("🤖 AI Kaizen Form Improvement Advisor")
        improvement_goal = st.text_input(
            "What do you want to improve on this form?",
            value="",
            placeholder="e.g., Reduce quote turnaround time and prevent scope creep on data center jobs..."
        )
        if st.button("✨ Generate AI Form Improvement Recommendations"):
            with st.spinner("Analyzing form workflow with Lean Kaizen principles..."):
                imp_prompt = (
                    f"Analyze the CMS Plus LLC '{target_form}' form (current custom fields: {cfg['custom_fields']}, "
                    f"extra clauses: {cfg['extra_legal_clauses']}). Goal: {improvement_goal or 'Maximize clarity, legal protection, and conversion'}.\n"
                    "Suggest 4 specific, high-impact improvements (new dropdowns, fields, media checklists, or legal protections) tailored for South Texas commercial/industrial maintenance."
                )
                advice = run_gemini(imp_prompt, task_type="reasoning")
                if advice:
                    st.markdown(advice)

    elif menu == "🔄 Cloud Workspace Sync":
        render_branded_form_header("Google Workspace & Drive Synchronization", "SYNC-2026", "READY")
        st.write("Target Organization: **Cleaning & Maintenance Solutions Plus LLC**")
        if st.button("Synchronize All Forms, Manuals, Media & Ledger Sheets"):
            st.success("All Quotes, Work Orders, SOP/MOPs, Job Descriptions, Invoices, and OEM Manuals synchronized securely.")

# =====================================================================
# 9. CUSTOMER PORTAL
# =====================================================================
elif st.session_state.role == "Customer":
    render_branded_form_header("Client Portfolio, Preventative PMs & Billing Portal", "ACCT-MFG-01", "ACTIVE CLIENT")
    target_acct = "ACCT-MFG-01"
    my_properties = st.session_state.properties[st.session_state.properties['Client_Code'] == target_acct]
    
    st.subheader("📍 Registered Assets, OEM Manuals & Recommended PM Roadmaps")
    for _, prop in my_properties.iterrows():
        with st.expander(f"Facility: {prop['Name']} — {prop['Address']}", expanded=True):
            prop_assets = st.session_state.equipment[st.session_state.equipment['Prop_ID'] == prop['Prop_ID']]
            for _, asset in prop_assets.iterrows():
                days_left = (asset['Warranty_End'] - date.today()).days
                status = f"🟢 ACTIVE ({days_left} Days Left)" if days_left >= 90 else (f"🟡 CRITICAL ({days_left} Days Left)" if days_left >= 0 else "🔴 EXPIRED")
                c1, c2, c3 = st.columns([2, 1, 1])
                c1.write(f"**{asset['Name']}** ({asset['Brand']} {asset['Model']})")
                c2.write(f"Provider: *{asset['Provider']}*")
                c3.write(f"Warranty: **{status}**")
                st.caption(f"📘 Manual on File: {asset['Manual_Title']}")
                if asset.get('Manual_URL'):
                    st.markdown(f"[📄 View OEM Manual PDF]({asset['Manual_URL']})")
                st.markdown("**📅 Manufacturer-Recommended PM Schedule:**")
                st.markdown(asset['OEM_PM_Schedule'])
                render_attachments_gallery(asset['Asset_ID'])
                st.write("---")

    st.subheader("🧾 Branded Invoices & Proof-of-Service Attachments")
    my_jobs = st.session_state.jobs[st.session_state.jobs['Client_Code'] == target_acct]
    for _, job in my_jobs.iterrows():
        fin = calculate_advanced_billing(job['Job_ID'])
        st.write(f"**Invoice `INV-{job['Job_ID']}`** — {job['Description']} | **Total: ${fin['Total']:,.2f}** (`{job['Payment_Status']}`)")
        render_attachments_gallery(f"INV-{job['Job_ID']}")
        render_attachments_gallery(job['Job_ID'])

    render_legal_literature_box()

# =====================================================================
# 10. TECHNICIAN PORTAL
# =====================================================================
elif st.session_state.role == "Tech":
    render_branded_form_header("Repair Hero — Field Technician Operations Portal", "TECH-FIELD", "ACTIVE DUTY")
    
    t_wo, t_manuals, t_diag = st.tabs([
        "📋 Assigned Work Orders, SOP/MOPs & Media Upload",
        "📘 OEM Service & Tech Manuals on File",
        "🤖 Live AI Field Diagnostic"
    ])

    with t_wo:
        st.subheader("Assigned Work Orders & Required SOP / MOP Procedures")
        for _, job in st.session_state.jobs.iterrows():
            jid = job['Job_ID']
            with st.expander(f"{jid} — {job['Description']} | {job['Doc_Type']} ({job['Assigned_Tech']})", expanded=True):
                st.markdown(job['SOP_MOP_Text'])
                matched_asset = st.session_state.equipment[st.session_state.equipment['Asset_ID'] == job['Asset_ID']]
                if not matched_asset.empty:
                    a_row = matched_asset.iloc[0]
                    st.info(f"**Attached Asset Reference:** {a_row['Brand']} {a_row['Model']} — `{a_row['Manual_Title']}` | {a_row['Tech_Manual_Notes']}")
                tech_media = st.file_uploader(
                    f"📸 Upload Before/After Photos, Inspection Videos, or Signed Checklist for {jid}:",
                    accept_multiple_files=True,
                    type=["png", "jpg", "jpeg", "webp", "mp4", "mov", "pdf"],
                    key=f"tech_up_{jid}"
                )
                if tech_media:
                    store_uploaded_attachments(tech_media, jid)
                render_attachments_gallery(jid)

    with t_manuals:
        st.subheader("Customer Site OEM Service Manuals & PM Checklists")
        for _, asset in st.session_state.equipment.iterrows():
            with st.expander(f"{asset['Brand']} {asset['Model']} — {asset['Name']} (Site: {asset['Prop_ID']})", expanded=True):
                st.markdown(f"**📘 Manual on File:** `{asset['Manual_Title']}`")
                if asset.get('Manual_URL'):
                    st.markdown(f"[🔗 Open / Download OEM Manual PDF]({asset['Manual_URL']})")
                st.write(f"**🔧 Tech Support Notes:** {asset['Tech_Manual_Notes']}")
                st.markdown(asset['OEM_PM_Schedule'])
                render_attachments_gallery(asset['Asset_ID'])

    with t_diag:
        st.subheader("Live AI Field Diagnostic & Code Copilot")
        job_sel = st.selectbox("Active Work Order Location:", st.session_state.jobs['Job_ID'].tolist())
        facility_env = st.selectbox("Facility Environment:", [
            "Automotive / Heavy Manufacturing Plant",
            "Gigawatt / Hyperscale Data Center (MOP & ESD Strict)",
            "Medical / Clinical Plaza (HIPAA Zone)",
            "Hospitality / Retail Shopping Center"
        ])
        trade_focus = st.selectbox("Primary Trade / System:", [
            "HVAC & Mechanical",
            "Electrical Controls & High-Bay Lighting (NEC / NFPA 70E Aligned)",
            "Plumbing & Condensate / Cooling Loops (IPC Aligned)",
            "Building Envelope, Roof Leak & ESD/HEPA Industrial Cleaning"
        ])
        camera_scan = st.camera_input("Capture Asset Serial Plate, Panel, or Fault Area")
        vocal_notes = st.text_input(
            "Diagnostic Notes:",
            value="",
            placeholder="Enter unit model, fault code, circuit/fixture issue, or roof/cleanroom detail..."
        )
        
        if st.button("Run AI Field Diagnostic"):
            if not vocal_notes.strip():
                st.warning("Enter diagnostic notes first.")
            else:
                with st.spinner("Running Lean 5-Whys, OEM Manual & Code Diagnostic..."):
                    tech_prompt = (
                        f"Work Order: {job_sel} | Environment: {facility_env} | Trade System: {trade_focus}. "
                        f"Field Technician Notes: '{vocal_notes}'. "
                        "Provide: (1) Lean 5-Whys root-cause analysis to prevent repeat callbacks, "
                        "(2) Step-by-step troubleshooting / MOP procedure & exact replacement parts, "
                        "(3) Relevant NEC/IPC/NFPA 70E/OSHA LOTO safety & Texas licensing permit boundary checks."
                    )
                    if camera_scan:
                        field_img = Image.open(camera_scan)
                        ai_guidance = run_gemini([tech_prompt, field_img], task_type="reasoning")
                    else:
                        ai_guidance = run_gemini(tech_prompt, task_type="reasoning")
                    if ai_guidance:
                        st.markdown("### 📋 AI Lean Diagnostic & Code Feedback")
                        st.markdown(ai_guidance)

    render_legal_literature_box()
