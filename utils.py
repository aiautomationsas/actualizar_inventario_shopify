from typing import Union
import pandas as pd
import numpy as np
from unidecode import unidecode
import re
import warnings

# Suppress the FutureWarning
warnings.filterwarnings("ignore", category=FutureWarning)

def limpiar_texto_url(texto: str) -> str:
    """Clean text to be used in URLs.
    
    Args:
        texto: Input text to clean
        
    Returns:
        Cleaned text suitable for URLs
    """
    texto = unidecode(texto)
    texto = re.sub(r'[^\w\s-]', '', texto)
    texto = texto.replace(" ", "-")
    return texto.lower()

def clean_ascii_characters(value: Union[str, float, int]) -> str:
    """Clean non-ASCII characters from a string.
    
    Args:
        value: Input value to clean
        
    Returns:
        Cleaned string with only ASCII characters
    """
    return ''.join(i if ord(i) < 128 else '' for i in unidecode(str(value)))

def clean_and_convert_to_int(df: pd.DataFrame, column_name: str) -> pd.DataFrame:
    """Clean non-numeric characters and convert the column to integers.
    
    Args:
        df: Input DataFrame
        column_name: Name of the column to clean and convert
        
    Returns:
        DataFrame with cleaned and converted column
    """
    df[column_name] = df[column_name].str.replace(r'[^0-9]', '', regex=True)
    df[column_name] = pd.to_numeric(df[column_name], errors='coerce').fillna(0).astype(np.int64)
    return df

def clean_characters(df: pd.DataFrame) -> pd.DataFrame:
    """Clean non-ASCII characters and convert specific columns to integers.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    df = df.applymap(clean_ascii_characters)
    df = clean_and_convert_to_int(df, 'FI_CODIGO')
    df = clean_and_convert_to_int(df, 'PRECIO')
    return df 