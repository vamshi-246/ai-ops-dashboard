import os
import matplotlib
# Use a non-interactive backend for Matplotlib to avoid UI thread conflicts
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import streamlit as st
from openai import OpenAI
import pandas as pd
import io
from contextlib import redirect_stdout
import uuid

def run_query(df: pd.DataFrame, question: str, provider: str, api_key: str, charts_dir: str = "exports/charts"):
    """
    Queries a DataFrame using the selected LLM by generating and executing Python code.
    This replaces the legacy 'pandasai' library which has dependency conflicts 
    on Python 3.13+.
    
    Args:
        df (pd.DataFrame): Dataframe to query
        question (str): Plain English question
        provider (str): The chosen LLM provider ('Google Gemini (Free)', 'Groq (Free)', 'OpenAI (Paid)', or 'Demo Mode')
        api_key (str): Corresponding API Key
        charts_dir (str): Location to save generated charts
        
    Returns:
        Any: The result (plot rendered inline or text returned)
    """
    os.makedirs(charts_dir, exist_ok=True)
    chart_path = f"{charts_dir}/chart_{uuid.uuid4().hex[:8]}.png"
    
    if provider == "Demo Mode" or api_key == "DEMO_MODE":
        import time
        time.sleep(1.5)
        numeric_cols = df.select_dtypes(include='number')
        if not numeric_cols.empty:
            fig, ax = plt.subplots(figsize=(6, 4))
            numeric_cols.mean().plot(kind='bar', ax=ax, title="Mock Plot: Average of Numeric Columns", color='#3B82F6')
            ax.set_ylabel("Average Value")
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            fig.savefig(chart_path, bbox_inches='tight')
            st.image(chart_path)
            plt.close('all')
            return f"**Demo Mode Activated!** 📊\n\nI processed your dataset containing **{len(df):,} rows** and **{len(df.columns)} columns**. I've generated a mock bar chart above showing the averages of your numeric columns to demonstrate the dashboard's capabilities."
        else:
            return f"**Demo Mode Activated!** 📊\n\nI processed your dataset containing **{len(df):,} rows** and **{len(df.columns)} columns**. However, there are no numeric columns to plot in this specific dataset."
            
    columns = ", ".join(df.columns.tolist())
    sample_data = df.head(3).to_markdown()
    
    prompt = f"""You are an expert data analyst. I have a pandas dataframe `df` with the following columns: {columns}
    
    Here is a sample of the data:
    {sample_data}
    
    The user asked: "{question}"
    
    Write a Python script that uses `df` to answer the user's question.
    - If the user asks for a chart or visualization, use `matplotlib.pyplot` (imported as `plt`). 
      Save the figure using exactly this path: `plt.savefig('{chart_path}', bbox_inches='tight')`.
      Then `print("CHART_SAVED")`.
    - If the user asks for a calculation, summary, or data extraction, `print()` the final result clearly so the user can read it.
    - Do NOT include markdown formatting like ```python, just the raw python code.
    - Do NOT re-import pandas or matplotlib. They are already imported.
    - Assume `df` is already loaded in the environment.
    """
    
    try:
        if provider == "Google Gemini (Free)":
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash",
                generation_config={
                    "temperature": 0.0,
                }
            )
            response = model.generate_content(prompt)
            code = response.text.strip()
            
        elif provider == "Groq (Free)":
            client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
            response = client.chat.completions.create(
                model="llama-3.3-70b-specdec",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )
            code = response.choices[0].message.content.strip()
            
        else:
            # OpenAI (Paid)
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )
            code = response.choices[0].message.content.strip()
        
        # Robust code block extraction
        if code.startswith("```"):
            newline_idx = code.find("\n")
            if newline_idx != -1:
                first_line = code[:newline_idx].strip()
                if first_line.startswith("```"):
                    code = code[newline_idx+1:]
            if code.endswith("```"):
                code = code[:-3]
        code = code.strip()
        
        # Clear any existing figures to avoid bleed-through
        plt.close('all')
        
        local_vars = {"df": df, "plt": plt, "pd": pd}
        f = io.StringIO()
        with redirect_stdout(f):
            exec(code, {}, local_vars)
        
        output = f.getvalue().strip()
        
        # Check if a chart file was saved directly
        if os.path.exists(chart_path):
            st.image(chart_path)
            plt.close('all')
            return "Plot rendered successfully."
            
        # Fallback: if script called plotting functions but didn't save, save it automatically
        try:
            fig = plt.gcf()
            if fig and fig.axes:
                fig.savefig(chart_path, bbox_inches='tight')
                st.image(chart_path)
                plt.close('all')
                return "Plot rendered successfully."
        except Exception:
            pass
            
        plt.close('all')
        
        if output:
            st.write(output)
            return output
        else:
            return "Query executed successfully, but no output was returned."
            
    except Exception as e:
        st.error(f"Failed to generate or execute query: {str(e)}")
        plt.close('all')
        return None
