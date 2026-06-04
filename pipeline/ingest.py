import pandas as pd

def load_data(file_like_object, file_name: str) -> pd.DataFrame:
    """
    Loads data from a CSV or Excel file into a pandas DataFrame.
    
    Args:
        file_like_object: File-like object uploaded by the user
        file_name (str): The name of the file (to determine the file type)
        
    Returns:
        pd.DataFrame: The loaded DataFrame
    
    Raises:
        ValueError: If the file type is not supported
    """
    ext = file_name.split('.')[-1].lower()
    if ext == 'csv':
        return pd.read_csv(file_like_object)
    elif ext in ['xlsx', 'xls']:
        return pd.read_excel(file_like_object)
    else:
        raise ValueError(f"Unsupported file format: '.{ext}'. Please upload a CSV or Excel file.")
