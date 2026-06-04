import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from pipeline.ingest import load_data
from pipeline.query import run_query
from pipeline.export import export_to_excel

# Load environment variables from .env file if present
load_dotenv()

# Configure page metadata and layout
st.set_page_config(
    page_title="Ops Intelligence Dashboard",
    page_icon="📈",
    layout="wide",
)

# Custom aesthetic styling for a premium look
st.markdown("""
<style>
    .main-title {
        color: #1E3A8A;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 700;
        margin-bottom: 5px;
    }
    .subtitle {
        color: #4B5563;
        font-size: 16px;
        margin-bottom: 25px;
    }
    .sidebar-title {
        color: #1E3A8A;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 600;
        margin-top: 10px;
        margin-bottom: 15px;
    }
    .kpi-card {
        background-color: #F8FAFC;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #3B82F6;
        margin-bottom: 20px;
    }
    .kpi-title {
        font-size: 14px;
        color: #64748B;
        font-weight: 500;
        margin-bottom: 5px;
    }
    .kpi-val {
        font-size: 26px;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }
</style>
""", unsafe_allow_html=True)

# Main Title and Description
st.markdown("<h1 class='main-title'>📈 Customer Operations Intelligence Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Interact with customer and operational datasets using plain English — no SQL or manual Excel filtering required.</p>", unsafe_allow_html=True)

# Sidebar Layout
st.sidebar.markdown("<h2 class='sidebar-title'>⚙️ Configuration</h2>", unsafe_allow_html=True)

# Select LLM Provider
provider = st.sidebar.selectbox(
    "LLM Provider",
    options=["Google Gemini (Free)", "Groq (Free)", "OpenAI (Paid)", "Demo Mode"],
    help="Select the AI backend. Gemini and Groq offer 100% free API tiers!"
)

api_key = None
if provider == "Google Gemini (Free)":
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        api_key = st.sidebar.text_input(
            "Gemini API Key",
            type="password",
            placeholder="AIzaSy... (from Google AI Studio)",
            help="Get a free API key from Google AI Studio (aistudio.google.com)."
        )
elif provider == "Groq (Free)":
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        api_key = st.sidebar.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_... (from Groq Console)",
            help="Get a free API key from Groq Console (console.groq.com)."
        )
elif provider == "OpenAI (Paid)":
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        api_key = st.sidebar.text_input(
            "OpenAI API Key",
            type="password",
            placeholder="sk-...",
            help="Provide your OpenAI API key. Requires billing details set up on platform.openai.com."
        )
else: # Demo Mode
    api_key = "DEMO_MODE"

if provider != "Demo Mode":
    if api_key:
        st.sidebar.success(f"{provider.split(' ')[0]} API Key loaded.")
    else:
        st.sidebar.info(f"Please enter your {provider.split(' ')[0]} API Key.")
else:
    st.sidebar.info("Demo Mode active (Mock visuals).")

# File upload section
st.sidebar.markdown("<h2 class='sidebar-title'>📁 Data Source</h2>", unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader(
    "Upload operational dataset",
    type=["csv", "xlsx", "xls"],
    help="Upload a CSV or Excel spreadsheet to query."
)

# Initialize Streamlit session states
if "df" not in st.session_state:
    st.session_state.df = None
if "prompt_history" not in st.session_state:
    st.session_state.prompt_history = []
if "file_name" not in st.session_state:
    st.session_state.file_name = None

# Ingest data when a new file is uploaded
if uploaded_file is not None and (st.session_state.file_name != uploaded_file.name):
    try:
        with st.spinner("Ingesting and parsing file..."):
            df = load_data(uploaded_file, uploaded_file.name)
            st.session_state.df = df
            st.session_state.file_name = uploaded_file.name
            st.session_state.prompt_history = []  # Reset query history for the new dataset
            st.sidebar.success(f"Loaded: {uploaded_file.name}")
    except Exception as e:
        st.sidebar.error(f"Failed to parse file: {str(e)}")

# Main app dashboard when data is available
if st.session_state.df is not None:
    df = st.session_state.df
    
    # Layout dashboard columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(
            f"<div class='kpi-card'><p class='kpi-title'>Total Records</p><p class='kpi-val'>{df.shape[0]:,}</p></div>",
            unsafe_allow_html=True
        )
    with col2:
        st.markdown(
            f"<div class='kpi-card'><p class='kpi-title'>Total Columns</p><p class='kpi-val'>{df.shape[1]}</p></div>",
            unsafe_allow_html=True
        )
    with col3:
        st.markdown(
            f"<div class='kpi-card'><p class='kpi-title'>Operational Export</p><p class='kpi-val'>Ready</p></div>",
            unsafe_allow_html=True
        )
        
    # Query Data UI
    st.subheader("💬 Ask Your Data Questions")
    
    # Show example queries expander (specifically aligned with business operations use cases)
    with st.expander("💡 View Example Queries"):
        st.markdown("""
        Try asking questions like:
        * *Which records are missing email addresses or contact details?*
        * *Show me a bar chart of the top 5 customers by sales target.*
        * *Summarize the dataset columns and target amounts.*
        * *What is the average target value?*
        """)
        
    query_col, submit_col = st.columns([6, 1])
    with query_col:
        question = st.text_input(
            "Enter your question in plain English:",
            placeholder="e.g., Show me a bar chart of sales target by category"
        )
    with submit_col:
        st.write("")  # padding
        st.write("")  # padding
        submitted = st.button("Query", use_container_width=True)

    if (submitted or (question and st.session_state.get('last_query') != question)) and question:
        # Save last query to prevent double triggering on reload
        st.session_state['last_query'] = question
        
        if not api_key and provider != "Demo Mode":
            st.error(f"Please enter your {provider.split(' ')[0]} API Key in the sidebar or set it in your environment.")
        else:
            with st.spinner("Analyzing data and generating response..."):
                try:
                    # Run the query pipeline
                    # Note: StreamlitResponseParser in query.py renders components directly inline
                    result = run_query(df, question, provider, api_key)
                    
                    # Update history
                    if question not in st.session_state.prompt_history:
                        st.session_state.prompt_history.append(question)
                except Exception as e:
                    st.error(f"Error querying dataset: {str(e)}")

    # Show dataset preview
    st.subheader("📋 Dataset Preview")
    st.dataframe(df.head(50), use_container_width=True)

    # Excel export utility
    try:
        excel_bytes = export_to_excel(df)
        st.download_button(
            label="📥 Export Dataset to Excel (.xlsx)",
            data=excel_bytes,
            file_name=f"exported_{st.session_state.file_name.split('.')[0]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=False
        )
    except Exception as e:
        st.error(f"Failed to generate Excel download: {str(e)}")

    # Show history of queries
    if st.session_state.prompt_history:
        st.subheader("⏳ Query History")
        for q in reversed(st.session_state.prompt_history):
            st.markdown(f"- *{q}*")
            
    # Reset Application state
    if st.sidebar.button("🗑️ Reset Application", use_container_width=True):
        st.session_state.df = None
        st.session_state.file_name = None
        st.session_state.prompt_history = []
        st.session_state.pop('last_query', None)
        st.rerun()

else:
    st.info("👈 Please upload a CSV or Excel file via the sidebar to get started.")
    
    # Visual onboarding for resume builders
    st.markdown("""
    ### Dashboard Features:
    
    - **Self-Service Analytics:** Business operators can query structured datasets directly without needing technical skills.
    - **CSV & Excel Compatibility:** Ingests and processes standard flat spreadsheets.
    - **Matplotlib Visualizations:** Generates inline charts automatically based on the user's plain text requests.
    - **Excel Reporting Engine:** Formats results and exports them to clean Excel documents.
    
    #### Getting Started:
    1. **Select Provider & API Key:** Choose Google Gemini (Free) or Groq (Free) and paste your free key in the sidebar.
    2. **Upload Dataset:** Try one of the files in `example_dataset/` (e.g. `Sales target.csv`).
    3. **Ask Question:** Type queries such as *"Show me a bar chart of sales target by category"* and watch the dashboard create it instantly.
    """)