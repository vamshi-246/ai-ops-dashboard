import io
import pandas as pd

def export_to_excel(data) -> bytes:
    """
    Converts a pandas DataFrame or Series into Excel formatted bytes.
    
    Args:
        data: A pandas DataFrame, Series, or other tabular structure
        
    Returns:
        bytes: Excel file data as a byte string
    """
    # Convert input to DataFrame if it isn't one
    if not isinstance(data, pd.DataFrame):
        if isinstance(data, pd.Series):
            df = data.to_frame()
        else:
            try:
                df = pd.DataFrame(data)
            except Exception:
                # Fallback: if data is not tabular, create a simple DataFrame
                df = pd.DataFrame({"Result": [str(data)]})
    else:
        df = data.copy()
        
    # Write to a bytes buffer
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Query Results')
    
    return output.getvalue()
