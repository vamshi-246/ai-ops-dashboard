# Multi-LLM Powered Customer Operations Intelligence Dashboard

A lightweight business intelligence tool that lets you upload customer or operational data and interact with it using plain English — no SQL, no manual filtering. Powered by a custom multi-LLM (Google Gemini, Groq, OpenAI) execution engine and Streamlit.

---

## What it does

Most small operations teams spend hours manually reading through spreadsheets to answer basic questions like *"how many leads came in this week?"* or *"which customers haven't been followed up?"*. This tool removes that friction.

You upload a CSV or Excel file, ask a question in plain English, and get an instant answer — along with charts and a structured summary you can export.

**Core capabilities:**
- Natural-language querying over uploaded customer/operational data (CSV, Excel)
- Auto-generated Python execution under the hood for dynamic data analysis
- Interactive dashboard with KPI cards, dynamic filters, and visualisations
- One-click export of cleaned, annotated reports to Excel

---

## Use cases

- **Customer intake processing** — upload a leads sheet, ask "show me all leads from this week with no follow-up," get a filtered summary instantly
- **CRM summarisation** — paste in a raw customer record export and generate a clean one-paragraph summary per entry
- **Operational reporting** — upload daily/weekly ops data and auto-generate a structured report with key metrics highlighted

---

## Tech stack

| Layer | Tools |
|---|---|
| UI | Streamlit |
| LLM integration | Google Gemini, Groq, or OpenAI API (Custom Multi-LLM Execution Engine) |
| Data processing | pandas |
| Visualisation | Matplotlib |
| Export | openpyxl |
| Environment | Python 3.10+, pip |

*Note: This repository originally used the `pandasai` library. To ensure compatibility with modern Python versions (3.13+) and newer pandas versions, the core LLM execution engine has been rewritten as a lightweight, custom integration with Google Gemini, Groq, and OpenAI APIs, eliminating external PandasAI dependencies.*

---

## Getting started

```bash
git clone https://github.com/vamshi-246/ai-ops-dashboard.git
cd ai-ops-dashboard
pip install -r requirements.txt
```

Choose your preferred LLM Provider in the sidebar and enter your API Key:
- **Google Gemini (Recommended & Free):** Get a key from [Google AI Studio](https://aistudio.google.com).
- **Groq (Free):** Get a key from [Groq Console](https://console.groq.com).
- **OpenAI (Paid):** Get a key from [OpenAI Platform](https://platform.openai.com).
- **Demo Mode:** Choose this to run mock visualizations without any API key.

Run the app:

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser, upload a CSV or Excel file, and start querying.

---

## Project structure

```
ai-ops-dashboard/
├── app.py               # Streamlit entry point
├── pipeline/
│   ├── __init__.py      # package marker
│   ├── ingest.py        # CSV / Excel ingestion and parsing
│   ├── query.py         # Custom Multi-LLM query execution engine
│   └── export.py        # openpyxl report generation
├── requirements.txt
└── README.md
```

---

## Example queries

> *"Summarise the top 5 customers by order value"*

> *"Which records are missing a contact email?"*

> *"Show me a bar chart of sales target by category"*

---

## Requirements

```
streamlit
openai
google-generativeai
pandas
matplotlib
openpyxl
python-dotenv
tabulate
```